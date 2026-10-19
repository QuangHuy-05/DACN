"""Tests for G2-3a (scripts/83_build_pilot_package.py).

Fixture texts are synthetic ("Mẫu" names, fictional numbers).  The real-data test rebuilds the package from the frozen
pilot review v2 into a temporary directory and asserts only counts, structure and byte identity, never text.
"""

from __future__ import annotations

import csv
import hashlib
import importlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

script = importlib.import_module("scripts.83_build_pilot_package")
REPO = Path(__file__).resolve().parents[1]
REAL_SOURCE = REPO / "data/interim/annotation/sprint04/pilot_review_20261008_v2"
REAL_PACKAGE = REPO / "data/interim/annotation/sprint04/pilot_package_20261020_v1"

TB729_IDS = [f"s4_pilot_hn0{n}{part}" for n in range(1, 8) for part in "ab"]
QHKT_IDS = [f"s4_pilot_qh0{n}" for n in range(1, 6)]
LABEL_CONFIG = """<View>
  <Text name="sample_id_display" value="$sample_id" />
  <Labels name="span_label" toName="address_text"><Label value="SoNha" /></Labels>
  <Text name="address_text" value="$text" />
  <Choices name="span_system" toName="address_text" perRegion="true"><Choice value="cu" /></Choices>
  <Choices name="address_system" toName="address_text"><Choice value="moi" /></Choices>
  <Choices name="review_flag" toName="address_text"><Choice value="unreadable_ocr" /></Choices>
  <TextArea name="review_note" toName="address_text" />
</View>
"""


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def entry(sample_id: str, source_key: str, number: int, image: Path | None) -> dict:
    text = f"Số {number} phố Mẫu Thử, phường Mẫu {number}"
    block = f"Trụ sở: {text} (ghi chú mẫu)"
    start = block.index(text)
    item = {
        "sample_id": sample_id, "source_key": source_key, "text": text, "source_block": block, "start": start,
        "end": start + len(text), "source_text_review": "HUMAN_REVIEW_REQUIRED", "address_system": None,
        "spans": None, "document_group": "doc_mau", "site_group": f"site_mau_{number}",
    }
    if image is None:
        item.update(extraction_method="HTML_LITERAL_SUBSTRING", locator={"line_number": number})
    else:
        item.update(extraction_method="AI_VISUAL_TRANSCRIPTION", locator={
            "page": 2, "row_position": number % 7 + 1, "bbox_normalized": [0.1, 0.2, 0.3, 0.4],
            "image_path": image.as_posix(), "image_sha256": sha(image.read_bytes())})
    return item


def make_source(root: Path) -> Path:
    source = root / "pilot_review_v2"
    source.mkdir()
    image = root / "page002.png"
    image.write_bytes(b"synthetic image bytes")
    queue = [entry(sid, "hanoi_tb729", i + 1, image) for i, sid in enumerate(TB729_IDS)]
    queue += [entry(sid, "qhkt_current", 30 + i, None) for i, sid in enumerate(QHKT_IDS)]
    queue.insert(0, entry("s4_pilot_qh06", "qhkt_notice_2024", 99, image))
    (source / "source_review_queue.json").write_text(json.dumps(queue, ensure_ascii=False, indent=2),
                                                     encoding="utf-8")
    (source / "label_config.xml").write_text(LABEL_CONFIG, encoding="utf-8")
    timing = ",".join(script.TIMING_COLUMNS) + "\r\n" + "".join(
        f"{e['sample_id']},,,,,,,\r\n" for e in queue)
    (source / "timing_log.csv").write_bytes(timing.encode("utf-8-sig"))
    write_manifest(source)
    return source


def write_manifest(source: Path) -> None:
    hashes = {name: sha((source / name).read_bytes()) for name in script.SOURCE_FILES}
    (source / "manifest.json").write_text(json.dumps({"output_sha256": hashes}), encoding="utf-8")


def build(source: Path, out: Path) -> tuple[int, str]:
    stderr = io.StringIO()
    with redirect_stdout(io.StringIO()), redirect_stderr(stderr):
        code = script.main(["--source-dir", str(source), "--out-dir", str(out)])
    return code, stderr.getvalue()


class PilotPackageSyntheticTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = make_source(self.root)
        self.out = self.root / "pkg_v1"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def built_tasks(self) -> list[dict]:
        code, err = build(self.source, self.out)
        self.assertEqual(code, 0, err)
        return json.loads((self.out / "pilot_import.json").read_text(encoding="utf-8"))

    def test_nineteen_tasks_without_qh06(self) -> None:
        tasks = self.built_tasks()
        ids = [t["data"]["sample_id"] for t in tasks]
        self.assertEqual(len(tasks), 19)
        self.assertEqual(len(set(ids)), 19)
        self.assertNotIn("s4_pilot_qh06", ids)
        self.assertEqual(sorted(ids), sorted(TB729_IDS + QHKT_IDS))

    def test_no_predictions_annotations_or_meta(self) -> None:
        tasks = self.built_tasks()
        for task in tasks:
            self.assertEqual(set(task), {"data"})
            self.assertEqual(set(task["data"]), {"sample_id", "text"})
        raw = (self.out / "pilot_import.json").read_text(encoding="utf-8")
        for word in ("predictions", "annotations", "spans", "address_system", "locator", "meta"):
            self.assertNotIn(word, raw)
        manifest = json.loads((self.out / "pilot_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual((manifest["predictions"], manifest["annotations"], manifest["gold_samples"]), (0, 0, 0))

    def test_text_matches_source_verbatim(self) -> None:
        tasks = self.built_tasks()
        queue = {e["sample_id"]: e for e in json.loads(
            (self.source / "source_review_queue.json").read_text(encoding="utf-8"))}
        for task in tasks:
            source = queue[task["data"]["sample_id"]]
            self.assertEqual(task["data"]["text"], source["text"])
            self.assertEqual(source["source_block"][source["start"]:source["end"]], task["data"]["text"])

    def test_order_is_seeded_shuffle(self) -> None:
        tasks = self.built_tasks()
        ids = [t["data"]["sample_id"] for t in tasks]
        self.assertNotEqual(ids, sorted(ids))
        manifest = json.loads((self.out / "pilot_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["task_order"], ids)
        self.assertEqual(manifest["seed"], 42)

    def test_label_config_copied_byte_for_byte(self) -> None:
        self.built_tasks()
        self.assertEqual((self.out / "label_config.xml").read_bytes(),
                         (self.source / "label_config.xml").read_bytes())

    def test_timing_log_and_image_check(self) -> None:
        tasks = self.built_tasks()
        order = [t["data"]["sample_id"] for t in tasks]
        with (self.out / "timing_log.csv").open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(tuple(reader.fieldnames), script.TIMING_COLUMNS)
            rows = list(reader)
        self.assertEqual([r["sample_id"] for r in rows], order)
        self.assertTrue(all(v == "" for r in rows for k, v in r.items() if k != "sample_id"))
        with (self.out / "tb729_image_check.csv").open(encoding="utf-8-sig", newline="") as stream:
            image_rows = list(csv.DictReader(stream))
        self.assertEqual(sorted(r["sample_id"] for r in image_rows), sorted(TB729_IDS))
        for row in image_rows:
            self.assertEqual(order[int(row["import_position"]) - 1], row["sample_id"])

    def test_rebuild_is_byte_identical(self) -> None:
        self.built_tasks()
        second = self.root / "pkg_v2"
        self.assertEqual(build(self.source, second)[0], 0)
        names = sorted(p.name for p in self.out.iterdir())
        self.assertEqual(names, sorted(p.name for p in second.iterdir()))
        for name in names:
            self.assertEqual((self.out / name).read_bytes(), (second / name).read_bytes(), name)

    def test_refuses_to_overwrite(self) -> None:
        self.built_tasks()
        before = {p.name: p.read_bytes() for p in self.out.iterdir()}
        code, err = build(self.source, self.out)
        self.assertEqual(code, 3)
        self.assertIn("refuse to overwrite", err)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.out.iterdir()})

    def test_source_hash_mismatch_stops(self) -> None:
        with (self.source / "timing_log.csv").open("ab") as stream:
            stream.write(b"x\r\n")
        code, err = build(self.source, self.out)
        self.assertEqual(code, 2)
        self.assertIn("HASH_MISMATCH", err)
        self.assertFalse(self.out.exists())

    def test_text_not_matching_source_block_fails(self) -> None:
        queue = json.loads((self.source / "source_review_queue.json").read_text(encoding="utf-8"))
        queue[1]["text"] = queue[1]["text"] + " sửa"
        (self.source / "source_review_queue.json").write_text(json.dumps(queue, ensure_ascii=False),
                                                              encoding="utf-8")
        write_manifest(self.source)
        code, err = build(self.source, self.out)
        self.assertEqual(code, 1)
        self.assertIn("source_block", err)
        self.assertFalse(self.out.exists())

    def test_unexpected_counts_fail(self) -> None:
        queue = json.loads((self.source / "source_review_queue.json").read_text(encoding="utf-8"))
        (self.source / "source_review_queue.json").write_text(json.dumps(queue[:-1], ensure_ascii=False),
                                                              encoding="utf-8")
        timing = (self.source / "timing_log.csv").read_bytes().split(b"\r\n")
        (self.source / "timing_log.csv").write_bytes(b"\r\n".join(timing[:-2] + [b""]))
        write_manifest(self.source)
        code, err = build(self.source, self.out)
        self.assertEqual(code, 1)
        self.assertIn("expected 20", err)

    def test_image_hash_mismatch_stops(self) -> None:
        (self.root / "page002.png").write_bytes(b"changed")
        code, err = build(self.source, self.out)
        self.assertEqual(code, 2)
        self.assertIn("image", err)


@unittest.skipUnless((REAL_SOURCE / "manifest.json").exists(), "pilot review v2 is local data (gitignored)")
class PilotPackageRealDataTest(unittest.TestCase):
    def test_rebuild_from_frozen_source(self) -> None:
        # Locator image paths and the recorded source_dir are repo-relative, as in the documented command.
        if Path.cwd().resolve() != REPO:
            self.skipTest("run from the repository root")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "pkg"
            code, err = build(REAL_SOURCE.relative_to(REPO), out)
            self.assertEqual(code, 0, err)
            tasks = json.loads((out / "pilot_import.json").read_text(encoding="utf-8"))
            ids = [t["data"]["sample_id"] for t in tasks]
            self.assertEqual(len(ids), 19)
            self.assertNotIn("s4_pilot_qh06", ids)
            self.assertTrue(all(set(t) == {"data"} and set(t["data"]) == {"sample_id", "text"} for t in tasks))
            manifest = json.loads((out / "pilot_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["tasks_by_source"], {"hanoi_tb729": 14, "qhkt_current": 5})
            if REAL_PACKAGE.exists():
                for path in REAL_PACKAGE.iterdir():
                    self.assertEqual(path.read_bytes(), (out / path.name).read_bytes(), path.name)


if __name__ == "__main__":
    unittest.main()
