"""Select C1 documents from metadata only (74/74p); never read C1 data rows."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import pickle
import random
import sys
import unicodedata

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
WORK = Path("data/interim/annotation/sprint04/c1_rural_s4_v1")
SUMMARY = Path("data/interim/evaluation/b0_dev_pooled_v2_20261112/pooled_summary.json")
SEED = 20261115
FIELDS = (
    "doc_id", "group", "province_new", "issuer", "doc_number", "doc_date",
    "url", "accessed_on", "status", "pages", "est_rows", "has_new_address",
    "has_old_ward_basis", "basis_note", "sha256",
)

# Province codes after the 2025 reform. The regional convention is explicit:
# Thanh Hoa through Lam Dong (including the Central Highlands) are Central.
PROVINCES = {
    "Hà Nội": ("01", "Bắc"), "Cao Bằng": ("04", "Bắc"),
    "Tuyên Quang": ("08", "Bắc"), "Điện Biên": ("11", "Bắc"),
    "Lai Châu": ("12", "Bắc"), "Sơn La": ("14", "Bắc"),
    "Lào Cai": ("15", "Bắc"), "Thái Nguyên": ("19", "Bắc"),
    "Lạng Sơn": ("20", "Bắc"), "Quảng Ninh": ("22", "Bắc"),
    "Bắc Ninh": ("24", "Bắc"), "Phú Thọ": ("25", "Bắc"),
    "Hải Phòng": ("31", "Bắc"), "Hưng Yên": ("33", "Bắc"),
    "Ninh Bình": ("37", "Bắc"), "Thanh Hóa": ("38", "Trung"),
    "Nghệ An": ("40", "Trung"), "Hà Tĩnh": ("42", "Trung"),
    "Quảng Trị": ("44", "Trung"), "Huế": ("46", "Trung"),
    "Đà Nẵng": ("48", "Trung"), "Quảng Ngãi": ("51", "Trung"),
    "Gia Lai": ("52", "Trung"), "Khánh Hòa": ("56", "Trung"),
    "Đắk Lắk": ("66", "Trung"), "Lâm Đồng": ("68", "Trung"),
    "Đồng Nai": ("75", "Nam"), "Hồ Chí Minh": ("79", "Nam"),
    "Tây Ninh": ("80", "Nam"), "Đồng Tháp": ("82", "Nam"),
    "Vĩnh Long": ("86", "Nam"), "An Giang": ("91", "Nam"),
    "Cần Thơ": ("92", "Nam"), "Cà Mau": ("96", "Nam"),
}
REGIONS = ("Bắc", "Trung", "Nam")
EXCLUDED_BANKS = ("techcombank", "vib", "vietinbank", "sacombank")


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFC", value).casefold().strip()
    for prefix in ("thành phố ", "tỉnh ", "tp. ", "tp "):
        if value.startswith(prefix):
            value = value[len(prefix):]
            break
    return " ".join(value.split())


PROVINCE_NAMES = {normalize(name): name for name in PROVINCES}


def canonical_province(value: str) -> str:
    return PROVINCE_NAMES.get(normalize(value), "")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_sources(path: Path) -> list[dict]:
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not set(FIELDS).issubset(reader.fieldnames or []):
            raise ValueError("sources.csv missing required columns")
        rows = list(reader)
    validate_sources(rows)
    return rows


def validate_sources(rows: list[dict]) -> None:
    ids = [row["doc_id"] for row in rows]
    if any(not value for value in ids) or len(ids) != len(set(ids)):
        raise ValueError("doc_id must be present and unique")
    urls = [row["url"] for row in rows]
    if any(not value for value in urls) or len(urls) != len(set(urls)):
        raise ValueError("url must be present and unique")
    for row in rows:
        if row["group"] not in ("C1-GOV", "C1-BANK", "THON"):
            raise ValueError("Unknown source group")
        if row["status"] not in ("DOWNLOADED", "NOT_ACCESSED", "LISTED_ONLY"):
            raise ValueError("Unknown source status")
        for key in ("has_old_ward_basis", "has_new_address"):
            if row[key] not in ("YES", "NO", "UNCLEAR"):
                raise ValueError("Unknown evidence status")
        for key in ("pages", "est_rows"):
            if row[key] != "" and (not str(row[key]).isdigit() or int(row[key]) < 0):
                raise ValueError("Invalid metadata count")
        if row["status"] == "DOWNLOADED":
            digest = row["sha256"]
            if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
                raise ValueError("Downloaded source requires SHA-256")
        if row["group"] == "C1-GOV" and not canonical_province(row["province_new"]):
            raise ValueError("Unknown post-reform province")
        if row["group"] == "C1-BANK" and not row["issuer"].strip():
            raise ValueError("Bank issuer is required")


def stratified_provinces(provinces: list[str], rng: random.Random) -> list[str]:
    provinces = sorted(set(provinces))
    if len(provinces) <= 8:
        return provinces
    strata = {region: sorted(p for p in provinces if PROVINCES[p][1] == region)
              for region in REGIONS}
    quotas = {region: 0 for region in REGIONS}
    # Equal allocation, with spare places redistributed in North/Central/South order.
    while sum(quotas.values()) < 8:
        for region in REGIONS:
            if quotas[region] < len(strata[region]) and sum(quotas.values()) < 8:
                quotas[region] += 1
    return sorted(p for region in REGIONS
                  for p in rng.sample(strata[region], quotas[region]))


def select_sources(rows: list[dict], seed: int = SEED) -> list[dict]:
    validate_sources(rows)
    # A missing old-unit basis cannot be repaired by reading document body rows.
    eligible = [row for row in rows if row["status"] == "DOWNLOADED"
                and row["has_old_ward_basis"] == "YES"
                and row["has_new_address"] == "YES"]
    gov = [row for row in eligible if row["group"] == "C1-GOV"
           and canonical_province(row["province_new"]) not in ("Hà Nội", "Hồ Chí Minh")]
    banks = [row for row in eligible if row["group"] == "C1-BANK"
             and not any(bank in row["issuer"].casefold() for bank in EXCLUDED_BANKS)]
    rng = random.Random(seed)
    provinces = stratified_provinces([canonical_province(r["province_new"]) for r in gov], rng)
    issuers = sorted({normalize(row["issuer"]) for row in banks})
    chosen_banks = sorted(rng.sample(issuers, 2)) if len(issuers) > 2 else issuers
    selected = [r.copy() for r in gov if canonical_province(r["province_new"]) in provinces]
    selected += [r.copy() for r in banks if normalize(r["issuer"]) in chosen_banks]
    return sorted(selected, key=lambda row: (row["group"], row["doc_id"]))


def select_pages(pages: int, seed: int = SEED) -> list[int]:
    # Operational convention: a long appendix is >50 pages; use 25 random pages.
    # This metadata rule is declared before any C1 transcription.
    pool = list(range(1, pages + 1))
    return sorted(random.Random(seed).sample(pool, 25)) if pages > 50 else pool


def count_dev_provinces(summary_path: Path, repo: Path = REPO) -> dict:
    if not summary_path.is_file():
        raise FileNotFoundError(summary_path)
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    paths = {
        "tb729": Path("data/interim/evaluation/a23_x6b_v6_20261110/dump_tb729.pkl"),
        "a15": Path("data/interim/evaluation/a23_x6b_v6_20261110/dump_a15.pkl"),
        "a19": Path("data/interim/evaluation/a23_x6b_v6_20261110/dump_a19.pkl"),
        "a24": SUMMARY.parent / "v6/dump_a24.pkl",
    }
    counts = Counter()
    evidence = []
    for name, relative in paths.items():
        path = repo / relative
        if not path.is_file():
            raise FileNotFoundError(path)
        digest = sha256(path)
        if digest != summary[name]["sha256"]:
            raise ValueError("B0 dump hash mismatch: " + name)
        # Trusted local B0 artifacts. Only scored/province are consumed for counts.
        with path.open("rb") as stream:
            data = pickle.load(stream)
        scored = [row for row in data["rows"] if row["scored"]]
        if len(scored) != summary[name]["rows"]:
            raise ValueError("B0 row count mismatch: " + name)
        for row in scored:
            province = canonical_province(str(row["province"]))
            if not province:
                raise ValueError("Unrecognized development province")
            counts[PROVINCES[province][0]] += 1
        evidence.append({"dataset": name, "path": relative.as_posix(), "sha256": digest,
                         "scored_rows": len(scored)})
    if sum(counts.values()) != summary["pooled"]["rows"]:
        raise ValueError("Pooled count mismatch")
    return {"summary_sha256": sha256(summary_path),
            "note": "pooled_summary.json has no province codes; count only from its hash-verified dumps",
            "rows_by_province_code": dict(sorted(counts.items())), "inputs": evidence}


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    work = REPO / WORK
    source_path = work / "sources.csv"
    rows = load_sources(source_path)
    selected = select_sources(rows, args.seed)
    dev = count_dev_provinces(REPO / SUMMARY)
    output = []
    pages_by_doc = {}
    for row in selected:
        province = canonical_province(row["province_new"])
        code, region = PROVINCES.get(province, ("", ""))
        pages = select_pages(int(row["pages"]), args.seed) if row["pages"] else []
        pages_by_doc[row["doc_id"]] = pages
        output.append({**row, "province_code": code, "region": region,
                       "dev_rows": dev["rows_by_province_code"].get(code, "") if code else "",
                       "in_dev": ("YES" if code in dev["rows_by_province_code"] else "NO") if code else "MULTI_PROVINCE_UNKNOWN",
                       "selected_pages": ";".join(map(str, pages))})
    write_csv(work / "selection.csv", output, list(FIELDS) + [
        "province_code", "region", "dev_rows", "in_dev", "selected_pages"])
    province_rows = []
    for name, (code, region) in PROVINCES.items():
        if name in {canonical_province(row["province_new"]) for row in rows if row["group"] == "C1-GOV"}:
            province_rows.append({"province_new": name, "province_code": code, "region": region,
                                  "dev_rows": dev["rows_by_province_code"].get(code, 0),
                                  "in_dev": "YES" if code in dev["rows_by_province_code"] else "NO"})
    write_csv(work / "province_dev_counts.csv", province_rows,
              ["province_new", "province_code", "region", "dev_rows", "in_dev"])
    raw_estimate = sum(int(row["est_rows"]) for row in selected if row["est_rows"])
    unknown = [r["doc_id"] for r in selected if not r["est_rows"]]
    manifest = {
        "schema_version": 1, "seed": args.seed, "sources_sha256": sha256(source_path),
        "script_sha256": sha256(Path(__file__)), "selected_doc_ids": [r["doc_id"] for r in selected],
        "selected_provinces": sorted({canonical_province(r["province_new"]) for r in selected if r["group"] == "C1-GOV"}),
        "selected_banks": sorted({r["issuer"] for r in selected if r["group"] == "C1-BANK"}),
        "selection_sha256": sha256(work / "selection.csv"),
        "selected_pages": pages_by_doc,
        "page_policy": "all pages at <=50; otherwise random 25 pages per document, reset seed per document",
        "gov_stratification": "equal allocation to non-empty regions; spare places redistributed North/Central/South",
        "raw_est_rows_document_total": raw_estimate, "unknown_est_rows": unknown,
        "raw_estimate_note": "unfiltered document totals, NOT a post-filter sample-size estimate; sampled-page totals unknown if any document is sampled",
        "target_main_rows": 450, "post_filter_rows": None,
        "sample_size_status": "NOT_ESTIMABLE_AFTER_FILTER",
        "source_counts": {group: dict(Counter(r["status"] for r in rows if r["group"] == group))
                          for group in ("C1-GOV", "C1-BANK", "THON")},
        "development": dev, "dev_counts_used_for_exclusion": False,
        "transcription_started": False, "inference_run": False,
    }
    (work / "selection_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: manifest[key] for key in (
        "selected_doc_ids", "raw_est_rows_document_total", "sample_size_status", "source_counts")},
        ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

