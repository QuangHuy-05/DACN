"""A1-IAA: build the text-only Label Studio package for the second human annotator.

Inputs are texts only (no owner or model labels). Output goes to
data/interim/annotation/sprint05/iaa_tung_package/. The mapping back to
sample_id lives in id_mapping.csv and is never placed in a task.
"""

from __future__ import annotations

import csv
import hashlib
import json
import random
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S4 = ROOT / "data" / "interim" / "annotation" / "sprint04"
OUT = ROOT / "data" / "interim" / "annotation" / "sprint05" / "iaa_tung_package"
SEED = 20261127
OLD_CONFIG = S4 / "track_package_20261020_v1" / "label_config.xml"  # s4-span-v3, has khac_type


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_config() -> str:
    text = OLD_CONFIG.read_text(encoding="utf-8")
    # The task field is item_id, so the sample ID header shows an opaque item ID.
    text = text.replace('<Text name="sample_id_display" value="$sample_id" />',
                        '<Text name="sample_id_display" value="$item_id" />')
    text = re.sub(r'value="Sprint 4 \(s4-span-v3\)[^"]*"',
                  'value="IAA (s4-span-v3 + addendum 41) - T0: select literal spans; label independently"', text)
    ET.fromstring(text)  # syntax check
    return text


def main() -> int:
    for path in (OLD_CONFIG, S4 / "candidate_pool_20261020_v1" / "repeat_set.csv",
                 S4 / "candidate_pool_20261020_v1" / "repeat_mapping_round1.csv",
                 S4 / "pilot_package_20261020_neutral_v1" / "pilot_import.json"):
        if not path.is_file():
            raise FileNotFoundError(path)
    items = []
    with (S4 / "candidate_pool_20261020_v1" / "repeat_mapping_round1.csv").open(encoding="utf-8-sig", newline="") as f:
        r1 = {r["display_id"]: r["sample_id"] for r in csv.DictReader(f)}
    with (S4 / "candidate_pool_20261020_v1" / "repeat_set.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            items.append(("repeat", row["display_id"], r1[row["display_id"]], row["text"]))
    pilot = json.loads((S4 / "pilot_package_20261020_neutral_v1" / "pilot_import.json").read_text(encoding="utf-8-sig"))
    for task in pilot:
        d = task["data"]
        items.append(("pilot", d["sample_id"], d["sample_id"], d["text"]))
    if len(items) != 49 or len({i[2] for i in items}) != 49:
        raise ValueError(f"expected 49 distinct samples, got {len(items)}")
    for it in items:
        if not unicodedata.is_normalized("NFC", it[3]):
            raise ValueError(f"text not NFC: {it[1]}")

    items.sort(key=lambda i: (i[0], i[1]))
    random.Random(SEED).shuffle(items)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "export").mkdir(exist_ok=True)
    (OUT / "label_config_v3.xml").write_text(build_config(), encoding="utf-8")
    tasks = [{"data": {"item_id": f"iaa_{n:03d}", "text": it[3]}} for n, it in enumerate(items, 1)]
    (OUT / "iaa_import.json").write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")
    with (OUT / "id_mapping.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "source", "source_display_id", "sample_id"])
        for n, it in enumerate(items, 1):
            w.writerow([f"iaa_{n:03d}", it[0], it[1], it[2]])
    manifest = {
        "package": "iaa_tung_package", "n_tasks": len(tasks), "shuffle_seed": SEED,
        "order_source_display_id": [it[1] for it in items],
        "guideline": "s4-span-v3 + sprint_05/41_guideline_addendum",
        "files": {n: sha256(OUT / n) for n in ("label_config_v3.xml", "iaa_import.json", "id_mapping.csv")},
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"n_tasks": len(tasks), "out": str(OUT)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
