"""A15 step 1: build the bank-branch transcription (report 48, section 3).  Output only in data/interim (gitignored).

* S2 (VIB, text-layer PDF): machine extraction of the table with PyMuPDF, no hand edit.  The last two columns are
  "Địa chỉ đầy đủ hiện tại" (old) and "Địa chỉ đầy đủ từ 1/7/2025" (new).  A row without STT and unit name whose
  address cells are non-empty continues the previous row across a page break and is joined to it.
* S1 (Techcombank, scanned PDF): visual transcription kept in `s1_techcombank_transcription.csv` of the same folder
  (columns page, stt, unit_name, old_text, new_text), merged here.

PyMuPDF is in the Windows Python, not in ~/.venv_dacn; run this script with the Windows Python:

    python scripts/98_extract_bank_appendices.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RAW = Path("data/raw/bank_notices")
S1_PDF = RAW / "techcombank_qd0418_2025_appendix.pdf"
S2_PDF = RAW / "vib_25tinh_20250701_appendix.pdf"
OUT_DIR = Path("data/interim/annotation/sprint04/bank_branches_s4_v1")
S1_TRANSCRIPTION = "s1_techcombank_transcription.csv"
COLUMNS = ["row_id", "source", "page", "stt", "unit_name", "old_text", "new_text", "extraction_method"]
HEADER_RE = re.compile(r"địa chỉ đầy đủ", re.IGNORECASE)
SECTION_RE = re.compile(r"^[IVXLC]+$")  # province section rows: Roman numeral, no address


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean(cell: str | None) -> str:
    return " ".join(str(cell or "").split())


def vib_rows(pdf: Path) -> tuple[list[dict], dict]:
    import fitz

    doc = fitz.open(pdf)
    rows: list[dict] = []
    stats = {"pages": doc.page_count, "raw_rows": 0, "header_rows": 0, "section_rows": 0, "continuations": 0,
             "empty_rows": 0}
    for pno in range(doc.page_count):
        for table in doc[pno].find_tables().tables:
            for raw in table.extract():
                stats["raw_rows"] += 1
                cells = [clean(c) for c in raw]
                if any(HEADER_RE.search(c) for c in cells) or (cells and cells[0] == "" and "(CN)" in cells):
                    stats["header_rows"] += 1
                    continue
                old, new = cells[-2], cells[-1]
                lead = [c for c in cells[:-2] if c]
                if not old and not new:
                    if lead and SECTION_RE.match(lead[0]):
                        stats["section_rows"] += 1
                    else:
                        stats["empty_rows"] += 1
                    continue
                stt = next((c for c in lead if re.fullmatch(r"\d+(\.\d+)?", c)), "")
                unit = next((c for c in lead if not re.fullmatch(r"\d+(\.\d+)?", c)), "")
                if not stt and not unit and rows:
                    prev = rows[-1]  # page-break continuation of the previous row
                    prev["old_text"] = clean(f"{prev['old_text']} {old}")
                    prev["new_text"] = clean(f"{prev['new_text']} {new}")
                    stats["continuations"] += 1
                    continue
                rows.append({"source": "S2_VIB", "page": pno + 1, "stt": stt, "unit_name": unit,
                             "old_text": old, "new_text": new, "extraction_method": "PDF_TEXT_LAYER_PYMUPDF"})
    return rows, stats


def s1_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        need = {"page", "stt", "unit_name", "old_text", "new_text"}
        if not need <= set(reader.fieldnames or []):
            raise SystemExit(f"{path}: missing columns {need - set(reader.fieldnames or [])}")
        return [{"source": "S1_TECHCOMBANK", "page": int(r["page"]), "stt": clean(r["stt"]),
                 "unit_name": clean(r["unit_name"]), "old_text": clean(r["old_text"]), "new_text": clean(r["new_text"]),
                 "extraction_method": "AI_VISUAL_TRANSCRIPTION"} for r in reader]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = ap.parse_args()
    out = REPO / args.out_dir
    for p in (S1_PDF, S2_PDF):
        if not (REPO / p).exists():
            raise SystemExit(f"missing {p}")
    if (out / "candidates.csv").exists():
        raise SystemExit(f"refuse to overwrite {out / 'candidates.csv'}; choose a new --out-dir")
    out.mkdir(parents=True, exist_ok=True)

    s2, s2_stats = vib_rows(REPO / S2_PDF)
    s1 = s1_rows(out / S1_TRANSCRIPTION)
    rows = []
    for prefix, part in (("tcb", s1), ("vib", s2)):
        for i, r in enumerate(part, 1):
            rows.append({"row_id": f"{prefix}_p{r['page']:02d}_r{i:03d}", **r})
    if len({r["row_id"] for r in rows}) != len(rows):
        raise SystemExit("row_id not unique")
    with (out / "candidates.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    report = {"s1_rows": len(s1), "s2_rows": len(s2), "s2_extraction": s2_stats,
              "s1_transcription_present": (out / S1_TRANSCRIPTION).exists(),
              "inputs": {str(S1_PDF): sha256(REPO / S1_PDF), str(S2_PDF): sha256(REPO / S2_PDF),
                         **({S1_TRANSCRIPTION: sha256(out / S1_TRANSCRIPTION)} if s1 else {})},
              "candidates_sha256": sha256(out / "candidates.csv"),
              "note": "addresses stay in data/interim (gitignored); declaration: docs/sprints/sprint_04/48"}
    (out / "extraction_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "inputs"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
