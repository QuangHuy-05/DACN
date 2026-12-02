"""Pure helpers for the R1 runtime measurement (stdlib only, loads in every runtime).

No label, gold or answer is read here.  Addresses come only from the text columns
``old_text`` / ``new_text`` of the BIDV candidate file (an already used development set).
"""
from __future__ import annotations

import csv
import math
import random

from pathlib import Path

SEED = 20261203
SAMPLE_SIZE = 300
WARMUP = 20
REPEATS = 3


def percentile(values, q: float) -> float:
    """Linear-interpolation percentile, q in [0, 100]."""
    data = sorted(float(v) for v in values)
    if not data:
        raise ValueError("EMPTY_VALUES")
    if not 0 <= q <= 100:
        raise ValueError("Q_OUT_OF_RANGE")
    pos = (len(data) - 1) * q / 100.0
    low, high = math.floor(pos), math.ceil(pos)
    return data[low] + (data[high] - data[low]) * (pos - low)


def median(values) -> float:
    return percentile(values, 50)


def latency_summary(seconds) -> dict:
    """p50/p95/mean/max in milliseconds from per-item seconds."""
    ms = [float(s) * 1000.0 for s in seconds]
    return {"n": len(ms), "p50_ms": percentile(ms, 50), "p95_ms": percentile(ms, 95),
            "mean_ms": sum(ms) / len(ms), "max_ms": max(ms)}


def throughput(items: int, seconds: float) -> float:
    if seconds <= 0:
        raise ValueError("NON_POSITIVE_SECONDS")
    return items / seconds


def median_of_repeats(rows: list[dict], key: str) -> float:
    return median([r[key] for r in rows])


def peak_rss_mb() -> float:
    """Peak resident set of this process: /proc VmHWM when present, else getrusage (KiB on Linux)."""
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) / 1024.0
    except OSError:
        pass
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def build_sample(candidates_csv: Path, normalize, size: int = SAMPLE_SIZE, seed: int = SEED) -> list[str]:
    """Fixed sample of distinct address strings (new side normalised as in script 141, old side raw)."""
    path = Path(candidates_csv)
    if not path.exists():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        for column in ("old_text", "new_text"):
            if column not in (reader.fieldnames or []):
                raise ValueError("MISSING_COLUMN:" + column)
        pool: list[str] = []
        for row in reader:
            pool.append(" ".join(normalize(row["new_text"]).split()))
            pool.append(" ".join(row["old_text"].split()))
    pool = sorted({t for t in pool if t})
    if len(pool) < size:
        raise ValueError(f"POOL_TOO_SMALL:{len(pool)}")
    return random.Random(seed).sample(pool, size)
