"""S4-BIDV helpers: parse BIDV notices (HTML) into old/new address pairs, and label-free checks.

Repo is public: no real address appears in code or tests. Pairs live in data/interim only.
The parser uses only the standard library (html.parser). Every <p>/<li>/<h*> block is one text unit;
an old-address block ("Dia chi cu: ...") must be followed directly by a new-address block.
"""
from __future__ import annotations

import re
import unicodedata
from html.parser import HTMLParser

BLOCK_TAGS = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th"}
OLD_LABEL = re.compile(r"^[-–•\s]*Địa chỉ cũ\s*:\s*", re.IGNORECASE)
NEW_LABEL = re.compile(r"^[-–•\s]*Địa chỉ mới\s*:\s*", re.IGNORECASE)
SKIP_TAGS = {"script", "style"}
MAX_HEADING = 160


def collapse(text: str) -> str:
    """Collapse all whitespace (including nbsp) to one space; NFC so accents compare reliably."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text).replace(" ", " ")).strip()


class BlockParser(HTMLParser):
    """Collects text per block element, in document order."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[str] = []
        self._buf: list[str] = []
        self._depth = 0
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self._skip += 1
        elif tag in BLOCK_TAGS:
            self._flush()
            self._depth += 1
        elif tag == "br" and self._depth:
            self._buf.append(" ")

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            self._skip = max(0, self._skip - 1)
        elif tag in BLOCK_TAGS:
            self._flush()
            self._depth = max(0, self._depth - 1)

    def handle_data(self, data):
        if self._depth and not self._skip:
            self._buf.append(data)

    def _flush(self) -> None:
        text = collapse("".join(self._buf))
        self._buf = []
        if text:
            self.blocks.append(text)

    def close(self):
        super().close()
        self._flush()


def parse_blocks(html: str) -> list[str]:
    parser = BlockParser()
    parser.feed(html)
    parser.close()
    return parser.blocks


def clean_value(text: str) -> str:
    """Drop trailing list punctuation (';' or '.') used as bullet terminators in the notice."""
    return collapse(text).rstrip(" ;.,")


def extract_pairs(html: str, doc_id: str) -> list[dict]:
    """One dict per old-address block. `status` is OK or UNCLEAR (new block missing or empty)."""
    blocks = parse_blocks(html)
    pairs, heading, row_no = [], "", 0
    for i, block in enumerate(blocks):
        if OLD_LABEL.match(block):
            row_no += 1
            old_raw = block
            nxt = blocks[i + 1] if i + 1 < len(blocks) else ""
            new_raw = nxt if NEW_LABEL.match(nxt) else ""
            old = clean_value(OLD_LABEL.sub("", old_raw))
            new = clean_value(NEW_LABEL.sub("", new_raw)) if new_raw else ""
            ok = bool(old and new)
            pairs.append({"doc_id": doc_id, "row_no": row_no, "ten_diem": heading,
                          "dia_chi_cu": old, "dia_chi_moi": new,
                          "verbatim": (old_raw + " || " + new_raw) if new_raw else old_raw,
                          "status": "OK" if ok else "UNCLEAR"})
        elif NEW_LABEL.match(block):
            continue
        elif len(block) <= MAX_HEADING and not block.startswith("Căn cứ"):
            heading = block
    return pairs


def old_text_in_verbatim(pair: dict) -> bool:
    """Automatic 100% source check: the old-address string occurs verbatim in the stored source text."""
    return bool(pair["dia_chi_cu"]) and pair["dia_chi_cu"] in pair["verbatim"] \
        and bool(pair["dia_chi_moi"]) and pair["dia_chi_moi"] in pair["verbatim"]



# ---------------------------------------------------------------- scoring helpers (pure, no I/O)
import math

from src.evaluation.s5_cv1 import informative, single_key

BOOTSTRAP = 10000
SEED = 20261014
BREAK_EVEN = 9  # U = correct - 9 * wrong, break-even accuracy 0.90
ACCURACY_TARGET = 0.90
GATE_MIN_MAIN = 30


def gate_status(main_rows: int) -> str:
    return "GATE_PASS" if main_rows >= GATE_MIN_MAIN else "GATE_FAIL"


def _ratio(units) -> float:
    den = float(units[:, 1].sum())
    return float(units[:, 0].sum()) / den if den else float("nan")


def _ci(units: list, clusters: list) -> dict | None:
    if not units or not any(u[1] for u in units):
        return None
    import numpy as np
    from src.evaluation.stats import cluster_bootstrap_ci
    out = cluster_bootstrap_ci(_ratio, np.array(units, dtype=float), clusters,
                               n_resamples=BOOTSTRAP, seed=SEED)
    return {k: out.get(k) for k in ("estimate", "ci_low", "ci_high", "n_clusters", "status")}


def summarize(rows: list, system: str, cluster_field: str = "cluster", with_ci: bool = True) -> dict:
    """Counts for one system. Row fields: gold, cluster (or doc), k, outcomes[system]."""
    acc, cov, sets, singles, correct, set2, hit2, abstain, gains = [], [], [], 0, 0, 0, 0, 0, []
    for r in rows:
        o = r["outcomes"][system]
        s = single_key(o)
        is_set = o["set_size"] >= 2 and not o["answered"]
        acc.append((float(s == r["gold"]), 1.0) if s is not None else (0.0, 0.0))
        cov.append((float(informative(o)), 1.0))
        sets.append((float(r["gold"] in o["set_keys"]), 1.0) if is_set else (0.0, 0.0))
        singles += s is not None
        correct += s is not None and s == r["gold"]
        set2 += is_set
        hit2 += is_set and r["gold"] in o["set_keys"]
        abstain += not informative(o)
        if is_set and r.get("k"):
            gains.append(math.log2(r["k"] / o["set_size"]))
    wrong = singles - correct
    n = len(rows)
    out = {"system": system, "rows": n, "clusters": len({r[cluster_field] for r in rows}),
           "informative": n - abstain, "coverage": (n - abstain) / n if n else None,
           "single": singles, "correct": correct, "silent_wrong": wrong,
           "accuracy": correct / singles if singles else None,
           "set_ge2": set2, "set_ge2_hit": hit2, "set_hit_rate": hit2 / set2 if set2 else None,
           "abstain": abstain, "U": correct - BREAK_EVEN * wrong,
           "g_mean": sum(gains) / len(gains) if gains else None}
    if with_ci:
        cl = [r[cluster_field] for r in rows]
        out["accuracy_ci"] = _ci(acc, cl)
        out["coverage_ci"] = _ci(cov, cl)
        out["set_hit_ci"] = _ci(sets, cl)
    return out


def criterion(metrics: dict) -> dict:
    """Declared criterion: single-answer accuracy >= 0.90 (point estimate, descriptive; small sample)."""
    acc = metrics["accuracy"]
    return {"accuracy_target": ACCURACY_TARGET,
            "verdict": None if acc is None else ("PASS_DESCRIPTIVE" if acc >= ACCURACY_TARGET else "FAIL_DESCRIPTIVE")}
