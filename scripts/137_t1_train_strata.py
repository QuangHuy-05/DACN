"""T1G gate: T1 label distribution and A4 text-only strata of Lai rows in train/dev. No training."""
import json
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation.s5_lai_strata import StrataTagger
from src.evaluation.adapters.heur_jw_adapter import HeuristicJaroWinklerAdapter
from src.modeling.labels import t1_target

CORPUS = ROOT / "data/processed/annotation/sprint03/corpus_train_dev_v2"


def main():
    manifest = json.loads((CORPUS / "manifest.json").read_text(encoding="utf-8"))
    gaz = HeuristicJaroWinklerAdapter(gazetteer_dir=ROOT / "data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2")
    tagger = StrataTagger(gaz)
    out = {}
    for split in ("train", "dev"):
        rows = [json.loads(l) for l in (CORPUS / f"{split}.jsonl").open(encoding="utf-8") if l.strip()]
        labels, masked, strata = Counter(), Counter(), Counter()
        for r in rows:
            _, eligible = t1_target(r, manifest)
            labels[str(r.get("address_system"))] += 1
            masked[(str(r.get("address_system")), eligible)] += 1
            if r.get("address_system") == "Lai":
                strata[tagger.tag(r["text"])] += 1
        out[split] = {"n": len(rows), "labels": dict(labels),
                      "masked": {f"{k[0]}|eligible={k[1]}": v for k, v in masked.items()},
                      "lai_strata": dict(strata)}
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
