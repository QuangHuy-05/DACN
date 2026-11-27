"""A1-IAA: scorer test on fake exports (no real labels)."""

import csv
import importlib
import json
import tempfile
import unittest
from pathlib import Path

mod = importlib.import_module("scripts.140_score_iaa")

TEXT_A = "12 Le Loi, phuong Ben Nghe, Thanh pho Ho Chi Minh"
TEXT_B = "Thon 4, xa Yen Xuan"


def region(rid, start, end, text, label, system, extra=()):
    base = {"id": rid, "to_name": "address_text", "type": "labels", "origin": "manual"}
    out = [
        {**base, "from_name": "span_label", "value": {"start": start, "end": end, "text": text, "labels": [label]}},
        {**base, "type": "choices", "from_name": "span_system",
         "value": {"start": start, "end": end, "text": text, "choices": [system]}},
    ]
    out += list(extra)
    return out


def whole(system):
    return {"id": "w", "from_name": "address_system", "to_name": "address_text", "type": "choices",
            "value": {"choices": [system]}}


def task(data, results):
    return {"data": data, "annotations": [{"id": 1, "result": results, "was_cancelled": False}]}


def khac_type(rid, start, end, text):
    return {"id": rid, "from_name": "khac_type", "to_name": "address_text", "type": "choices",
            "value": {"start": start, "end": end, "text": text, "choices": ["duoi_cap_xa"]}}


class IaaScorerTest(unittest.TestCase):
    def test_load_and_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            mapping = tmp / "id_mapping.csv"
            mapping.write_text("item_id,source,source_display_id,sample_id\n"
                               "iaa_001,pilot,P01,P01\niaa_002,repeat,r1_01,sA\n", encoding="utf-8-sig")
            exp = tmp / "export"
            exp.mkdir()
            # Second annotator: sample P01 identical to owner, sample sA differs on one span.
            t1 = task({"item_id": "iaa_001", "text": TEXT_A},
                      region("a", 0, 2, "12", "SoNha", "khong_xac_dinh")
                      + region("b", 3, 9, "Le Loi", "TenDuong", "khong_xac_dinh") + [whole("moi")])
            t2 = task({"item_id": "iaa_002", "text": TEXT_B},
                      region("a", 0, 6, "Thon 4", "Khac", "khong_xac_dinh", [khac_type("a", 0, 6, "Thon 4")])
                      + region("b", 8, 19, "xa Yen Xuan", "PhuongXa", "moi") + [whole("moi")])
            (exp / "second.json").write_text(json.dumps([t1, t2]), encoding="utf-8")
            second = mod.load_second(exp, mapping)
            self.assertEqual(set(second), {"P01", "sA"})
            self.assertEqual(len(second["sA"]["spans"]), 2)  # khac_type dropped, not rejected

            owner = {
                "P01": {"text": TEXT_A, "address_system": "moi", "spans": second["P01"]["spans"]},
                "sA": {"text": TEXT_B, "address_system": "cu",
                       "spans": [s for s in second["sA"]["spans"] if s["label"] != "Khac"]},
            }
            mod.RESAMPLES = 200
            rep = mod.score_subset(owner, second, ["P01", "sA"])
            self.assertEqual(rep["n_samples"], 2)
            micro = rep["t0_exact_span_micro"]
            self.assertEqual((micro["total_tp"], micro["total_fp"], micro["total_fn"]), (3, 1, 0))
            self.assertEqual(rep["t1_agreement"]["eligible"], 2)
            self.assertEqual(rep["t1_agreement"]["agree"], 1)
            self.assertIsNotNone(rep["t0_token_kappa"]["kappa"])

    def test_unknown_item_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            mapping = tmp / "m.csv"
            mapping.write_text("item_id,source,source_display_id,sample_id\niaa_001,pilot,P01,P01\n",
                               encoding="utf-8-sig")
            exp = tmp / "e.json"
            exp.write_text(json.dumps([task({"item_id": "iaa_999", "text": TEXT_A}, [])]), encoding="utf-8")
            with self.assertRaises(ValueError):
                mod.load_second(exp, mapping)


if __name__ == "__main__":
    unittest.main()
