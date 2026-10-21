"""G3-1: check that every number of the results chapter is traceable to a committed result file.

No experiment is run and nothing is written. The script
  1. reads docs/report/number_sources.csv (one row per printed occurrence: key, printed value, source file, locator);
  2. reads each value from its source (CSV/JSONL filter, JSON path, or a section of a markdown report) and compares
     it with the printed value, allowing only the rounding implied by the printed decimals (as in report 14);
  3. extracts every number of docs/report/chapter_results.tex (Vietnamese format: "0,965", "10.597", "−0,203")
     and checks that each occurrence is covered by a row with the same printed value, and that no row is unused.

Locator syntax (column `locator`):
  CSV / JSONL : "col=value&col=value -> target"   exactly one row must match; JSONL keys may be dotted (a.b)
                "%26" in a value stands for a literal "&"
  JSON        : "a.b.0.c"                         dotted path, integer parts index lists
  Markdown    : "section=<heading text>"          the printed text must appear verbatim in that section
Column `scale` multiplies the source value before comparing (100 for a percentage printed from a share).

Run from the repository root (stdlib only, any runtime):
  python -m scripts.79_check_report_numbers
Exit code 0 if everything matches, 1 if a value differs, a source is missing or a number is not covered.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEX = ROOT / "docs/report/chapter_results.tex"
DEFAULT_CSV = ROOT / "docs/report/number_sources.csv"
REQUIRED_COLUMNS = ("key", "printed", "source", "locator", "scale", "note")

# Macros whose (single, brace-delimited) argument is an identifier, a path, a date or a source reference, not a
# result number: their content is removed before numbers are extracted.
SKIP_ARG_MACROS = (
    "texttt", "path", "lbl", "url", "href", "label", "ref", "eqref", "cite", "src", "data", "bc", "ngay", "rel",
    "idm", "addr", "sprint", "phan", "Phan", "tang", "Tang", "nhom", "hang", "hypersetup", "begin", "end", "cmidrule", "multicolumn", "input", "include", "file",
)
# Unicode minus, plus or ASCII hyphen directly before a digit is part of the number.
NUMBER_RE = re.compile(
    r"(?<![\w.,\\-])(?:[−+]|-(?=\d))?(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?(?![\w])"
)


def parse_vn_number(text: str) -> Decimal:
    """'−0,203' -> Decimal('-0.203'); '10.597' -> 10597; trailing '%' is ignored."""
    value = text.strip().rstrip("%").replace("−", "-").replace("+", "")
    value = value.replace(".", "").replace(",", ".")
    return Decimal(value)


def printed_decimals(text: str) -> int:
    value = text.strip().rstrip("%")
    return len(value.split(",", 1)[1]) if "," in value else 0


def strip_tex(text: str) -> str:
    """Remove comments and the arguments of non-numeric macros, keep the running text."""
    text = re.sub(r"(?<!\\)%.*", "", text)
    for macro in SKIP_ARG_MACROS:
        pattern = re.compile(r"\\" + macro + r"\*?(\[[^\]]*\]|\([^)]*\))?\{")
        while True:
            match = pattern.search(text)
            if not match:
                break
            depth, index = 1, match.end()
            while index < len(text) and depth:
                depth += {"{": 1, "}": -1}.get(text[index], 0)
                index += 1
            text = text[: match.start()] + " " + text[index:]
    # control words like \section or \\ carry no numbers; lengths are not used in the chapter
    return re.sub(r"\\[A-Za-z]+", " ", text)


def extract_numbers(tex_text: str) -> list[str]:
    return [match.group(0) for match in NUMBER_RE.finditer(strip_tex(tex_text))]


def normalise_token(text: str) -> str:
    return text.strip().rstrip("%").replace("−", "-")


def _parse_filter(locator: str) -> tuple[list[tuple[str, str]], str]:
    if "->" not in locator:
        raise ValueError(f"locator needs '->': {locator}")
    # the last '->' separates the target column (a filter value may itself contain '->')
    left, target = locator.rsplit("->", 1)
    conditions = []
    for part in left.split("&"):
        part = part.strip()
        if part:
            name, _, value = part.partition("=")
            # "%26" stands for a literal "&" inside a filter value (e.g. group=gold=cu%26D)
            conditions.append((name.strip(), value.strip().replace("%26", "&")))
    return conditions, target.strip()


def _dotted(record, path: str):
    current = record
    for part in path.split("."):
        if isinstance(current, list):
            current = current[int(part)]
        elif isinstance(current, dict):
            if part not in current:
                raise KeyError(path)
            current = current[part]
        else:
            raise KeyError(path)
    return current


def _select(records: list, locator: str, getter):
    conditions, target = _parse_filter(locator)
    matches = [r for r in records if all(str(getter(r, name)) == value for name, value in conditions)]
    if len(matches) != 1:
        raise LookupError(f"{len(matches)} rows match '{locator}'")
    return getter(matches[0], target)


def _csv_get(record: dict, name: str):
    if name not in record:
        raise KeyError(name)
    return record[name]


def read_markdown_section(path: Path, heading: str) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    start, level = None, 0
    for index, line in enumerate(lines):
        match = re.match(r"^(#+)\s+(.*)$", line)
        if match and start is None and heading in match.group(2):
            start, level = index, len(match.group(1))
        elif match and start is not None and len(match.group(1)) <= level:
            return "\n".join(lines[start:index])
    if start is None:
        raise LookupError(f"section '{heading}' not found in {path.name}")
    return "\n".join(lines[start:])


def number_in_text(printed: str, text: str) -> bool:
    """True if `printed` occurs in `text` as a whole number token ("10" does not match inside "105" or "0,10")."""
    pattern = r"(?<!\d)(?<!\d[,.])" + re.escape(printed) + r"(?!\d)(?![,.]\d)"
    return re.search(pattern, text) is not None


_CACHE: dict = {}


def read_source_value(source: Path, locator: str):
    """Return the raw value (str/number) for CSV/JSON/JSONL, or the section text for markdown."""
    suffix = source.suffix.lower()
    if suffix == ".md":
        return read_markdown_section(source, locator.split("=", 1)[1].strip())
    if source not in _CACHE:
        if suffix == ".csv":
            with source.open(encoding="utf-8-sig", newline="") as handle:
                _CACHE[source] = list(csv.DictReader(handle))
        elif suffix == ".jsonl":
            with source.open(encoding="utf-8") as handle:
                _CACHE[source] = [json.loads(line) for line in handle if line.strip()]
        elif suffix == ".json":
            _CACHE[source] = json.loads(source.read_text(encoding="utf-8"))
        else:
            raise ValueError(f"unsupported source type: {source.name}")
    data = _CACHE[source]
    if suffix == ".csv":
        return _select(data, locator, _csv_get)
    if suffix == ".jsonl":
        return _select(data, locator, lambda r, n: _dotted(r, n) if _has_path(r, n) else None)
    return _dotted(data, locator)


def _has_path(record, path: str) -> bool:
    try:
        _dotted(record, path)
        return True
    except (KeyError, IndexError, ValueError, TypeError):
        return False


def check_row(row: dict, root: Path) -> str | None:
    """None if the printed value matches its source, otherwise a short reason."""
    source = root / row["source"]
    if not source.exists():
        return f"MISSING_SOURCE {row['source']}"
    try:
        raw = read_source_value(source, row["locator"])
    except (LookupError, KeyError, IndexError, ValueError) as error:
        return f"LOCATOR_ERROR {error}"
    printed = row["printed"].strip()
    if source.suffix.lower() == ".md":
        return None if number_in_text(printed, raw) else f"NOT_IN_SECTION '{printed}'"
    try:
        expected = parse_vn_number(printed)
        value = Decimal(str(raw)) * Decimal(row["scale"] or "1")
    except (InvalidOperation, ValueError):
        return f"NOT_NUMERIC source={raw!r}"
    tolerance = Decimal(5) * Decimal(10) ** (-(printed_decimals(printed) + 1)) + Decimal("1e-9")
    if abs(value - expected) > tolerance:
        return f"VALUE_MISMATCH printed={printed} source={raw}"
    return None


def load_rows(csv_path: Path) -> list[dict]:
    if not csv_path.exists():
        raise FileNotFoundError(csv_path)
    with csv_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"number_sources.csv lacks columns: {missing}")
        return list(reader)


def run_checks(tex_path: Path, csv_path: Path, root: Path = ROOT) -> dict:
    rows = load_rows(csv_path)
    if not tex_path.exists():
        raise FileNotFoundError(tex_path)
    problems: list[str] = []
    keys = Counter(row["key"] for row in rows)
    problems += [f"DUPLICATE_KEY {key}" for key, count in keys.items() if count > 1]
    for row in rows:
        reason = check_row(row, root)
        if reason:
            problems.append(f"{row['key']}: {reason}")
    occurrences = Counter(normalise_token(t) for t in extract_numbers(tex_path.read_text(encoding="utf-8")))
    covered = Counter(normalise_token(row["printed"]) for row in rows)
    for token, count in sorted(occurrences.items()):
        if covered[token] < count:
            problems.append(f"UNCOVERED '{token}': {count} in tex, {covered[token]} rows")
    for token, count in sorted(covered.items()):
        if occurrences[token] < count:
            problems.append(f"UNUSED_ROWS '{token}': {count} rows, {occurrences[token]} in tex")
    return {"rows": len(rows), "numbers_in_tex": sum(occurrences.values()), "problems": problems}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tex", type=Path, default=DEFAULT_TEX)
    parser.add_argument("--sources", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    result = run_checks(args.tex, args.sources, args.root)
    for problem in result["problems"]:
        print(problem)
    print(f"rows={result['rows']} numbers_in_tex={result['numbers_in_tex']} problems={len(result['problems'])}")
    return 1 if result["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
