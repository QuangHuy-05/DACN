import unittest

from shapely.geometry import LineString, Polygon

from src.evaluation.s5_g0_gates import (
    buffered_line_components, discordance_flag, discordance_rate, exact_name_match,
    frontage_number, key_to_typefree, outside_counts, parse_house_number, parse_point,
    same_parity, to_local_metres, typefree_ward_key,
)


class G0PureHelpersTest(unittest.TestCase):
    def test_name_and_numbers(self):
        self.assertTrue(exact_name_match("Thôn Hoà Bình", "thôn Hòa Bình"))
        self.assertTrue(exact_name_match("Đường Qui Nhơn", "đường Quy Nhơn"))
        self.assertFalse(exact_name_match("Thôn 1", "Thôn 10"))
        self.assertFalse(exact_name_match("Phường 1", "Phường 11"))
        self.assertFalse(exact_name_match("Tân An", "Tân Ân"))
        self.assertFalse(exact_name_match("", ""))

    def test_house_numbers(self):
        for value, expected in (("12A", 12), ("12/3/5", 12),
                                ("số 5 ngõ 120", 120), ("không số", None)):
            self.assertEqual(parse_house_number(value), expected)

    def test_discordance(self):
        self.assertIsNone(discordance_rate(0, 0))
        self.assertFalse(discordance_flag(3, 20))
        self.assertTrue(discordance_flag(4, 20))
        self.assertFalse(discordance_flag(2, 9))
        with self.assertRaises(ValueError):
            discordance_rate(11, 10)

    def test_frontage_and_parity(self):
        self.assertEqual(frontage_number("12A"), 12)
        self.assertEqual(frontage_number("12/3/5"), 12)
        self.assertEqual(frontage_number("184-186"), 184)
        self.assertIsNone(frontage_number("số 5 ngõ 120"))
        self.assertTrue(same_parity(12, 4))
        self.assertFalse(same_parity(12, 5))
        self.assertFalse(same_parity(None, 5))

    def test_typefree_key_exact_numbers(self):
        a = typefree_ward_key("Hà Nội", "Long Biên", "Phường Ngọc Lâm")
        self.assertEqual(a, typefree_ward_key("Thành phố Hà Nội", "Quận Long Biên", "Ngọc Lâm"))
        self.assertEqual(key_to_typefree("hà nội|quận 3|phường 5"), ("hà nội", "3", "5"))
        self.assertNotEqual(key_to_typefree("hà nội|quận 3|phường 1"), key_to_typefree("hà nội|quận 3|phường 11"))
        self.assertEqual(typefree_ward_key("x", "y", "Thuỵ Hoà"), typefree_ward_key("x", "y", "Thụy Hòa"))

    def test_point_and_outside(self):
        self.assertEqual(parse_point("node:21.05,105.87"), (105.87, 21.05))
        self.assertIsNone(parse_point(""))
        square = Polygon([(0, 0), (1, 0), (1, 1), (0, 1)])
        self.assertEqual(outside_counts(square, [0.5, 2, 1], [0.5, 2, 0.5]), (1, 3))

    def test_buffer_components(self):
        lat = 21.0
        poly = to_local_metres(Polygon([(105.0, lat), (105.001, lat), (105.001, lat + .001), (105.0, lat + .001)]), lat)
        near = to_local_metres(LineString([(105.0015, lat), (105.0015, lat + .001)]), lat)
        far = to_local_metres(LineString([(105.01, lat), (105.01, lat + .001)]), lat)
        self.assertEqual(buffered_line_components([near, far], poly), (1, 1))
        self.assertEqual(buffered_line_components([far], poly), (0, 0))


if __name__ == "__main__":
    unittest.main()
