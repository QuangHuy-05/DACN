"""Pure tests for the isolated Sprint 5 province aliases."""
import unittest
import importlib
import tempfile
from pathlib import Path
from types import SimpleNamespace

from src.evaluation.s5_province_alias import normalize_address_province, normalize_province_segment


class ProvinceAliases(unittest.TestCase):
    def test_declared_aliases(self):
        for value in ("HCM", "TP.HCM", "TP HCM", "TPHCM", "Tp. Hồ Chí Minh", "Thành phố HCM"):
            with self.subTest(value=value):
                self.assertEqual(normalize_province_segment(value), "Thành phố Hồ Chí Minh")
        for value in ("HN", "TP.HN", "TP HN"):
            with self.subTest(value=value):
                self.assertEqual(normalize_province_segment(value), "Thành phố Hà Nội")

    def test_only_final_segment_changes(self):
        self.assertEqual(normalize_address_province("HCM, Xã Giả, HN"),
                         "HCM, Xã Giả, Thành phố Hà Nội")
        self.assertEqual(normalize_address_province("Xã Giả, Tỉnh Giả"), "Xã Giả, Tỉnh Giả")


class ScoreGates(unittest.TestCase):
    def test_score_refuses_hash_mismatch(self):
        module = importlib.import_module('scripts.121_run_t2_s3')
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'input').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch before gold'):
                module.verify_score_hashes(root, {'input': '0' * 64})

    def test_c2_ignores_singleton_hits_in_both_parts(self):
        a24 = importlib.import_module('scripts.110_run_t2_a24_final_reserve')
        rows = [dict(cluster='a', set_size=1, set_hit=1),
                dict(cluster='b', set_size=2, set_hit=0),
                dict(cluster='c', set_size=3, set_hit=1)]
        units = a24.multi_set_ci_units(rows)
        self.assertEqual(sum(r['answered'] for r in units), 2)
        self.assertEqual(sum(r['correct'] for r in units), 1)


class OverlapBothSides(unittest.TestCase):
    def test_each_side_and_missing_values(self):
        module = importlib.import_module('scripts.121_run_t2_s3')
        used = {'new_texts': {'new known'}, 'old_texts': {'old known'},
                'new_sites': {('n', '1', 'street')}, 'old_sites': {('o', '1', 'street')}}
        check = module.overlap_flags
        self.assertEqual(check('NEW KNOWN', '', None, None, used), (True, False))
        self.assertEqual(check('', 'OLD KNOWN', None, None, used), (False, True))
        self.assertEqual(check('', '', ('n', '1', 'street'), ('o', '1', 'street'), used), (True, True))
        self.assertEqual(check('', '', None, None, used), (False, False))

    def test_filter_removes_either_side_after_earlier_filters(self):
        module = importlib.import_module('scripts.121_run_t2_s3')
        gold = SimpleNamespace(status='RESOLVED', key=('old',))
        address = SimpleNamespace(house='1', street='Đường Giả')
        candidates = [SimpleNamespace(key=('old',)), SimpleNamespace(key=('other',))]
        for new, old, expected in ((True, False, 'OVERLAP_USED_SET'),
                                   (False, True, 'OVERLAP_USED_SET'),
                                   (True, True, 'OVERLAP_USED_SET'),
                                   (False, False, 'MAIN')):
            self.assertEqual(module.filter_status(gold, address, address, candidates, '', new, old), expected)
        self.assertEqual(module.filter_status(gold, address, address, candidates, 'NO_WARD', True, True), 'NO_NEW_WARD')


if __name__ == "__main__":
    unittest.main()
