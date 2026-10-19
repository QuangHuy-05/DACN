"""Tests for G2-4a (src/data/sprint4_candidate_pool.py, scripts/82_freeze_candidate_pool.py).

Every address below is synthetic ("Mẫu" names, fictional numbers); the real-data test reads the frozen pool at run
time and asserts only counts and structure, never text.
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

from src.data import sprint4_candidate_pool as pool

script = importlib.import_module("scripts.82_freeze_candidate_pool")
REPO = Path(__file__).resolve().parents[1]
REAL_POOL = REPO / "data/interim/annotation/sprint04/candidate_pool_20261020_v1"


def tb729_row(row_id: str, code: str, new: str, old: str | None = "Số 9 phố Cũ Mẫu, phường Cũ Một, quận Mẫu",
              multi: bool = False, gaz: str = "MATCH", pilot: str = "", closed: bool = True) -> dict:
    if old is None:
        block, split, has_old = new, "NONE", False
    else:
        block = f"{new} (địa chỉ cũ: {old}" + (")" if closed else "")
        split, has_old = ("SPLIT" if closed else "SPLIT_UNCLOSED"), True
    return {
        "row_id": row_id, "document_group": pool.DOC_TB729, "page": "2", "row_position": "1",
        "reference_ward_code": code, "address_block": block, "new_address_part": new,
        "old_address_part": old or "", "has_old_address": str(has_old), "old_address_split": split,
        "old_gazetteer_check": gaz if has_old else "NO_OLD_ADDRESS", "new_part_names_unit": "True",
        "multi_location": str(multi), "bbox_normalized": "[0.1, 0.2, 0.3, 0.4]", "image_sha256": "ab" * 32,
        "matches_pilot_sample_id": pilot, "source_text_review": "HUMAN_REVIEW_REQUIRED",
    }


def tb243_row(row_id: str, unit: str, text: str, mismatch: bool = False) -> dict:
    return {
        "row_id": row_id, "document_group": pool.DOC_TB243, "unit_by_address": unit, "address_no_phone": text,
        "has_old_number_note": "False", "text_layer_suspect": "False", "ward_mismatch": str(mismatch),
        "restored_from_pdf": "False", "multi_point": "False", "phone_token_inside_address": "False",
        "text_layer_page": "1", "source_line_start": "3", "source_line_end": "4",
    }


SYLLABLES = ("An", "Bích", "Cầm", "Dũng", "Gia", "Hạnh", "Khuê", "Lâm", "Minh", "Ngân", "Oanh", "Phúc", "Quế",
             "Sơn", "Thắm", "Uyên", "Vĩnh", "Xuân", "Yến", "Đạt")


def fake_name(i: int, salt: int) -> str:
    """Distinct fictional two-syllable names so synthetic rows are not near duplicates of each other."""
    a = SYLLABLES[(i * 7 + salt) % len(SYLLABLES)]
    b = SYLLABLES[(i * 3 + salt * 5 + i // len(SYLLABLES)) % len(SYLLABLES)]
    return f"{a} {b} {i * 37 + salt}"


def synthetic_inputs(n_hn: int = 40, n_hcm: int = 30) -> dict:
    hn = []
    for i in range(n_hn):
        hn.append(tb729_row(
            f"tb729_p02_r{i + 1:02d}", f"{100 + i // 2:05d}",
            f"Số {i * 41 + 3}/{i + 2} ngõ {fake_name(i, 1)}, phường Mẫu {i}",
            f"Khu tập thể {fake_name(i, 2)} tổ {i * 19 + 4}, phường Cũ {i}, quận Cũ {i % 5}",
            multi=(i % 3 == 0), gaz=("WARD_NOT_FOUND" if i % 7 == 0 else "MATCH"),
            pilot=("s4_pilot_hn01a;s4_pilot_hn01b" if i == 0 else ""),
        ))
    hcm, codes = [], {}
    for i in range(n_hcm):
        unit = f"Phường Mẫu Nam {i}"
        codes[pool.tone_key(unit)] = f"{20000 + i}"
        hcm.append(tb243_row(f"tb243_r{i + 1:03d}", unit, f"{i * 53 + 5} đại lộ {fake_name(i, 3)}, phường Mẫu Nam {i}",
                             mismatch=(i % 4 == 0)))
    first = hn[0]
    cut = pool.split_offsets(first["address_block"])
    pilot = [
        {"sample_id": "s4_pilot_hn01a", "source_key": "hanoi_tb729", "text": first["new_address_part"],
         "start": cut["new"][0], "end": cut["new"][1], "document_group": pool.DOC_TB729, "site_group": "s"},
        {"sample_id": "s4_pilot_hn01b", "source_key": "hanoi_tb729", "text": first["old_address_part"],
         "start": cut["old"][0], "end": cut["old"][1], "document_group": pool.DOC_TB729, "site_group": "s"},
        {"sample_id": "s4_pilot_qh01", "source_key": "qhkt_current", "text": "Số 1 đường Khác, phường Mẫu Nam 1",
         "start": 0, "end": 10, "document_group": "doc_qhkt_current", "site_group": "x"},
    ]
    corpus = {"train": [{"sample_id": "tr1", "text": "Số 1 đường Không Liên Quan, xã Xa"}],
              "dev": [], "test": [{"sample_id": "te1", "text": "Số 2 đường Không Liên Quan, xã Xa"}]}
    return {"hn": hn, "hcm": hcm, "codes": codes, "old_to_new": {}, "pilot": pilot, "corpus": corpus}


class SplitAndSampleTests(unittest.TestCase):
    def test_split_offsets_closed_unclosed_and_none(self):
        block = "Số 1 phố Mẫu (địa chỉ cũ: Số 2 phố Cũ)"
        cut = pool.split_offsets(block)
        self.assertEqual(block[slice(*cut["new"])], "Số 1 phố Mẫu")
        self.assertEqual(block[slice(*cut["old"])], "Số 2 phố Cũ")
        unclosed = "Số 1 phố Mẫu (địa chỉ cũ: Số 2 phố Cũ."
        self.assertEqual(unclosed[slice(*pool.split_offsets(unclosed)["old"])], "Số 2 phố Cũ.")
        self.assertIsNone(pool.split_offsets("Số 1 phố Mẫu (Số 2 phố Cũ)")["old"])

    def test_tb729_new_old_and_single(self):
        rows = [tb729_row("tb729_p02_r01", "00100", "Số 1 phố Mẫu, phường Mẫu", multi=True, gaz="DISTRICT_MISMATCH"),
                tb729_row("tb729_p02_r02", "00101", "Số 3 phố Mẫu, phường Mẫu Hai", old=None)]
        samples = pool.build_tb729_samples(rows)
        self.assertEqual([s.part for s in samples], ["NEW", "OLD", "SINGLE"])
        new, old, single = samples
        self.assertEqual(rows[0]["address_block"][new.start:new.end], new.text)
        self.assertEqual(rows[0]["address_block"][old.start:old.end], old.text)
        self.assertEqual(new.ward_group, old.ward_group)
        self.assertIn("OLD_GAZ_DISTRICT_MISMATCH", old.flags)
        self.assertNotIn("OLD_GAZ_DISTRICT_MISMATCH", new.flags)
        self.assertIn(pool.FLAG_QUANHUYEN_SURFACE, old.flags)
        self.assertTrue(new.hard and old.hard)
        self.assertEqual(single.text, rows[1]["address_block"])

    def test_tb729_offset_disagreement_is_an_error(self):
        row = tb729_row("tb729_p02_r01", "00100", "Số 1 phố Mẫu")
        row["new_address_part"] = "Số 1 phố Mẫu sửa"
        with self.assertRaises(pool.PoolError):
            pool.build_tb729_samples([row])

    def test_tb243_uses_address_no_phone_and_needs_known_unit(self):
        row = tb243_row("tb243_r001", "Phường Mẫu Hoà", "5 đường Thử, phường Mẫu Hoà", mismatch=True)
        row["address_raw"] = "5 đường <SDT> Thử"
        sample = pool.build_tb243_samples([row], {pool.tone_key("Phường Mẫu Hòa"): "20001"})[0]
        self.assertEqual(sample.text, row["address_no_phone"])
        self.assertEqual((sample.start, sample.end), (0, len(row["address_no_phone"])))
        self.assertEqual(sample.ward_group, "site_ward_20001")
        self.assertTrue(sample.hard)
        with self.assertRaises(pool.PoolError):
            pool.build_tb243_samples([row], {})

    def test_pilot_alignment_detects_offset_drift(self):
        data = synthetic_inputs(4, 2)
        samples = pool.build_tb729_samples(data["hn"])
        self.assertEqual(pool.check_pilot_alignment(samples, data["pilot"]), [])
        data["pilot"][1]["start"] += 1
        self.assertEqual(len(pool.check_pilot_alignment(samples, data["pilot"])), 1)

    def test_pilot_mentions_map_old_ward_to_new_codes(self):
        pilot = [{"sample_id": "q1", "source_key": "qhkt", "text": "Số 1 đường Khác, Phường Cũ Hoà"},
                 {"sample_id": "q2", "source_key": "qhkt", "text": "Số 2 đường Khác, phường Mẫu Mới"}]
        out = pool.pilot_ward_groups(pilot, {pool.tone_key("Phường Mẫu Mới"): "300"},
                                     {pool.tone_key("Phường Cũ Hòa"): {"301", "302"}})
        self.assertEqual(out, {"q1": {"site_ward_301", "site_ward_302"}, "q2": {"site_ward_300"}})


class DedupeTests(unittest.TestCase):
    def make(self, sid, doc, ward, text, row=None):
        return pool.Sample(sid, doc, ward, row or sid, "SINGLE", text, 0, len(text))

    def test_internal_rules(self):
        a = self.make("a", pool.DOC_TB729, "site_ward_1", "Số 12 ngõ Mẫu, phường Thử Một")
        b = self.make("b", pool.DOC_TB729, "site_ward_2", "Số 12 ngõ Mẫu, phường Thử Một")      # exact, other ward
        c = self.make("c", pool.DOC_TB243, "site_ward_9", "số 12 ngõ mẫu phường thử một")        # normalized, other city
        d = self.make("d", pool.DOC_TB729, "site_ward_3", "Số 12 ngõ Mẫu, phường Thử Mộtt")     # near, other ward
        decisions, union = pool.dedupe([a, b, c, d], [])
        by_pair = {(r["left_id"], r["right_id"]): r for r in decisions}
        self.assertEqual(by_pair[("a", "b")]["decision"], pool.DECISION_MERGE)
        self.assertEqual(by_pair[("a", "c")]["decision"], pool.DECISION_KEEP)
        self.assertEqual(by_pair[("a", "d")]["match_type"], pool.MATCH_NEAR)
        self.assertEqual(b.role, pool.ROLE_EXCLUDED_INTERNAL)
        self.assertEqual(c.role, pool.ROLE_EXCLUDED_INTERNAL)  # duplicate text is excluded even across documents
        self.assertEqual(d.role, pool.ROLE_TRACK)
        self.assertEqual(union.find("site_ward_2"), union.find("site_ward_1"))
        self.assertEqual(union.find("site_ward_3"), union.find("site_ward_1"))
        self.assertNotEqual(union.find("site_ward_9"), union.find("site_ward_1"))
        self.assertTrue(all(r["reviewed_by"] for r in decisions))

    def test_pilot_sample_is_canonical(self):
        a = self.make("a", pool.DOC_TB729, "site_ward_1", "Số 5 phố Mẫu")
        p = self.make("p", pool.DOC_TB729, "site_ward_2", "Số 5 phố Mẫu")
        p.role = pool.ROLE_PILOT
        pool.dedupe([a, p], [])
        self.assertEqual((a.role, p.role), (pool.ROLE_EXCLUDED_INTERNAL, pool.ROLE_PILOT))

    def test_sprint3_rules(self):
        s1 = self.make("s1", pool.DOC_TB243, "site_ward_1", "Số 7 đường Mẫu, xã Thử")
        s2 = self.make("s2", pool.DOC_TB243, "site_ward_2", "Số 8 đường Mẫu Khác, xã Thử Hai")
        s3 = self.make("s3", pool.DOC_TB243, "site_ward_3", "Số 9 đường Mẫu Ba, xã Thử Ba")
        externals = [pool.ExternalText("t1", "S3_TEST", "Số 7 đường Mẫu, xã Thửa"),       # near test -> exclude
                     pool.ExternalText("t2", "S3_TRAIN", "số 8 đường mẫu khác xã thử hai"),  # normalized train
                     pool.ExternalText("t3", "S3_DEV", "Số 9 đường Mẫu Ba, xã Thử Bà")]     # near dev -> flag
        decisions, _ = pool.dedupe([s1, s2, s3], externals)
        self.assertEqual(s1.role, pool.ROLE_EXCLUDED_S3_TEST)
        self.assertEqual(s2.role, pool.ROLE_EXCLUDED_S3_TRAIN_DEV)
        self.assertEqual(s3.role, pool.ROLE_TRACK)
        self.assertIn(pool.FLAG_S3_NEAR_TRAIN_DEV, s3.flags)
        self.assertEqual([r["decision"] for r in decisions],
                         [pool.DECISION_EXCLUDE, pool.DECISION_EXCLUDE, pool.DECISION_FLAG])
        self.assertEqual(pool.unresolved_s3_overlap([s1, s2, s3], decisions), 0)
        s1.role = pool.ROLE_TRACK
        self.assertEqual(pool.unresolved_s3_overlap([s1, s2, s3], decisions), 1)


class SelectionTests(unittest.TestCase):
    def test_allocate_minimum_one_and_total(self):
        alloc = pool.allocate({"a": 100, "b": 10, "c": 1, "d": 0}, 15)
        self.assertEqual(sum(alloc.values()), 15)
        self.assertEqual(alloc["c"], 1)
        self.assertEqual(alloc["d"], 0)
        self.assertGreater(alloc["a"], alloc["b"])
        self.assertEqual(pool.allocate({"a": 2}, 5), {"a": 2})

    def test_freeze_repeat_set_and_track(self):
        data = synthetic_inputs()
        result = pool.freeze(data["hn"], data["hcm"], data["pilot"], data["codes"], data["old_to_new"],
                             data["corpus"])
        samples = result["samples"]
        repeat = [s for s in samples if s.role == pool.ROLE_REPEAT]
        self.assertEqual(len(repeat), 30)
        self.assertEqual(sum(1 for s in repeat if s.document_group == pool.DOC_TB729), 15)
        sites, rows = {}, set()
        for s in repeat:
            sites[s.site_group] = sites.get(s.site_group, 0) + 1
            self.assertNotIn(s.source_row_id, rows)
            rows.add(s.source_row_id)
            self.assertNotIn(pool.FLAG_PILOT_SITE, s.flags)
        self.assertLessEqual(max(sites.values()), 2)
        pilot_sites = {s.site_group for s in samples if s.role == pool.ROLE_PILOT}
        self.assertTrue(pilot_sites.isdisjoint(sites))
        # The QH-KT pilot names "phường Mẫu Nam 1": that TB243 group is a pilot site.
        hcm1 = next(s for s in samples if s.source_row_id == "tb243_r002")
        self.assertIn(pool.FLAG_PILOT_SITE, hcm1.flags)
        self.assertEqual(hcm1.role, pool.ROLE_TRACK)
        # Hard strata are represented.
        self.assertTrue(any(s.hard for s in repeat if s.document_group == pool.DOC_TB243))
        # Track ranks: contiguous, only TRACK, first rank from TB729, one site group's samples consecutive.
        ranked = sorted((int(s.priority_rank), s) for s in samples if s.priority_rank)
        self.assertEqual([r for r, _ in ranked], list(range(1, len(ranked) + 1)))
        self.assertTrue(all(s.role == pool.ROLE_TRACK for _, s in ranked))
        self.assertEqual(ranked[0][1].document_group, pool.DOC_TB729)
        seen, last = set(), None
        for _, s in ranked:
            if s.site_group != last:
                self.assertNotIn(s.site_group, seen)
                seen.add(s.site_group)
                last = s.site_group
        self.assertEqual(len(result["repeat_rows"]), 30)
        self.assertEqual({r["display_id"] for r in result["repeat_rows"]},
                         {r["display_id"] for r in result["mapping_rows"]})
        self.assertEqual(result["counts"]["samples_total"],
                         sum(v["samples"] for v in result["counts"]["by_role"].values()))

    def test_freeze_is_deterministic(self):
        first = synthetic_inputs()
        second = synthetic_inputs()
        a = pool.freeze(first["hn"], first["hcm"], first["pilot"], first["codes"], {}, first["corpus"])
        b = pool.freeze(second["hn"], second["hcm"], second["pilot"], second["codes"], {}, second["corpus"])
        self.assertEqual(a["sample_rows"], b["sample_rows"])
        self.assertEqual(a["mapping_rows"], b["mapping_rows"])

    def test_small_pool_gives_fewer_than_30(self):
        data = synthetic_inputs(6, 4)
        result = pool.freeze(data["hn"], data["hcm"], data["pilot"], data["codes"], {}, data["corpus"])
        self.assertLess(len(result["repeat_rows"]), 30)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_rows(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


class ScriptTests(unittest.TestCase):
    def build_layout(self, root: Path) -> list[str]:
        data = synthetic_inputs()
        tb729 = root / "tb729/candidates.csv"
        tb243 = root / "tb243/candidates.csv"
        write_rows(tb729, data["hn"])
        write_rows(tb243, data["hcm"])
        (root / "tb729/transcription_manifest.json").write_text(
            json.dumps({"outputs_sha256": {"candidates.csv": sha(tb729)}}), encoding="utf-8")
        (root / "tb243/run_manifest.json").write_text(
            json.dumps({"outputs_sha256": {"candidates.csv": sha(tb243)}}), encoding="utf-8")
        pilot = root / "pilot/source_review_queue.json"
        pilot.parent.mkdir()
        pilot.write_text(json.dumps(data["pilot"], ensure_ascii=False), encoding="utf-8")
        (root / "pilot/manifest.json").write_text(
            json.dumps({"output_sha256": {"source_review_queue.json": sha(pilot)}}), encoding="utf-8")
        gaz = root / "gaz"
        edges = [{"old_province": "Tỉnh Cũ", "old_ward": f"Phường Cũ Nam {i}", "new_province": script.HCM_PROVINCE,
                  "new_ward": f"Phường Mẫu Nam {i}", "new_ward_code": f"{20000 + i}"} for i in range(30)]
        write_rows(gaz / "edges.csv", edges)
        write_rows(gaz / "non_atomic_transitions.csv", [{"new_province": script.HCM_PROVINCE,
                                                         "new_ward": "Đặc khu Mẫu", "new_ward_code": "29999"}])
        (gaz / "manifest.json").write_text(json.dumps({"output_sha256": {
            "edges.csv": sha(gaz / "edges.csv"),
            "non_atomic_transitions.csv": sha(gaz / "non_atomic_transitions.csv")}}), encoding="utf-8")
        corpus = root / "corpus"
        corpus.mkdir()
        registry = []
        for split, name in (("train", "train.jsonl"), ("dev", "dev.jsonl"), ("test", "test_benchmark_t0.jsonl")):
            rows = data["corpus"][split]
            (corpus / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                                       encoding="utf-8")
            registry += [{"sample_id": r["sample_id"], "split": split, "source_group": "g",
                          "text_sha256": hashlib.sha256(r["text"].encode("utf-8")).hexdigest()} for r in rows]
        (corpus / "identity_registry.jsonl").write_text("".join(json.dumps(r) + "\n" for r in registry),
                                                        encoding="utf-8")
        (corpus / "manifest.json").write_text(json.dumps({"output_sha256": {
            n: sha(corpus / n) for n in ("train.jsonl", "dev.jsonl", "test_benchmark_t0.jsonl",
                                         "identity_registry.jsonl")}}), encoding="utf-8")
        return ["--tb729", str(tb729), "--tb243", str(tb243), "--pilot", str(pilot), "--gazetteer", str(gaz),
                "--corpus-dir", str(corpus)]

    def call(self, argv: list[str]) -> int:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return script.main(argv)

    def test_run_twice_byte_identical_and_refuse_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args = self.build_layout(root)
            self.assertEqual(self.call(args + ["--out-dir", str(root / "out_v1")]), 0)
            self.assertEqual(self.call(args + ["--out-dir", str(root / "out_v2")]), 0)
            for name in script.OUTPUT_FILES:
                self.assertEqual((root / "out_v1" / name).read_bytes(), (root / "out_v2" / name).read_bytes())
                self.assertTrue((root / "out_v1" / name).read_bytes().startswith(b"\xef\xbb\xbf"))
            manifest = json.loads((root / "out_v1/pool_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["seed"], 42)
            self.assertEqual(manifest["rows_out"]["repeat_set.csv"], 30)
            self.assertEqual(manifest["outputs_sha256"]["samples.csv"], sha(root / "out_v1/samples.csv"))
            self.assertEqual(self.call(args + ["--out-dir", str(root / "out_v1")]), 3)
            with (root / "out_v1/repeat_set.csv").open(encoding="utf-8-sig") as stream:
                self.assertEqual(list(csv.DictReader(stream))[0].keys(), set(pool.REPEAT_COLUMNS))

    def test_hash_mismatch_is_input_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args = self.build_layout(root)
            with (root / "tb243/candidates.csv").open("a", encoding="utf-8") as stream:
                stream.write("\n")
            self.assertEqual(self.call(args + ["--out-dir", str(root / "out")]), 2)
            self.assertFalse((root / "out").exists())


@unittest.skipUnless((REAL_POOL / "pool_manifest.json").exists(), "frozen pool not present (data/interim is local)")
class RealPoolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (REAL_POOL / "samples.csv").open(encoding="utf-8-sig", newline="") as stream:
            cls.samples = list(csv.DictReader(stream))
        with (REAL_POOL / "repeat_mapping_round1.csv").open(encoding="utf-8-sig", newline="") as stream:
            cls.mapping = list(csv.DictReader(stream))
        cls.manifest = json.loads((REAL_POOL / "pool_manifest.json").read_text(encoding="utf-8"))

    def test_counts_and_structure(self):
        self.assertEqual(len(self.samples), 562)  # 198*2 + 1 TB729 parts + 165 TB243
        self.assertEqual(len({r["sample_id"] for r in self.samples}), 562)
        self.assertEqual(sum(1 for r in self.samples if r["role"] == pool.ROLE_PILOT), 14)
        self.assertEqual(len(self.mapping), 30)
        self.assertEqual(self.manifest["counts"]["unresolved_s3_overlap"], 0)
        repeat_sites = {}
        for row in self.mapping:
            repeat_sites[row["site_group"]] = repeat_sites.get(row["site_group"], 0) + 1
        self.assertLessEqual(max(repeat_sites.values()), 2)
        pilot_sites = {r["site_group"] for r in self.samples if r["role"] == pool.ROLE_PILOT or
                       pool.FLAG_PILOT_SITE in r["flags"].split(";")}
        self.assertTrue(pilot_sites.isdisjoint(repeat_sites))
        ranks = sorted(int(r["priority_rank"]) for r in self.samples if r["priority_rank"])
        self.assertEqual(ranks, list(range(1, len(ranks) + 1)))
        self.assertEqual(len(ranks), sum(1 for r in self.samples if r["role"] == pool.ROLE_TRACK))

    def test_outputs_match_manifest(self):
        for name, digest in self.manifest["outputs_sha256"].items():
            self.assertEqual(sha(REAL_POOL / name), digest)


if __name__ == "__main__":
    unittest.main()
