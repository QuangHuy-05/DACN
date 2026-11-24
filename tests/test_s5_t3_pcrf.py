import unittest

from src.evaluation.s5_t3_pcrf import combine_fields, spans_to_fields


class SpansToFieldsTest(unittest.TestCase):
    TEXT = 'So 5 Pho A, Phuong B, Quan C, Tinh D'

    def span(self, label, piece):
        start = self.TEXT.index(piece)
        return dict(start=start, end=start + len(piece), label=label)

    def test_maps_labels_by_offset(self):
        spans = [self.span('SoNha', 'So 5'), self.span('TenDuong', 'Pho A'), self.span('PhuongXa', 'Phuong B'),
                 self.span('QuanHuyen', 'Quan C'), self.span('TinhThanh', 'Tinh D')]
        self.assertEqual(spans_to_fields(self.TEXT, spans),
                         dict(province='Tinh D', district='Quan C', ward='Phuong B', house='So 5', street='Pho A'))

    def test_missing_and_other_labels_stay_empty(self):
        fields = spans_to_fields(self.TEXT, [self.span('Ngo/Hem', 'So 5')])
        self.assertEqual(set(fields.values()), {''})

    def test_last_span_wins(self):
        spans = [self.span('TenDuong', 'Pho A'), self.span('TenDuong', 'Phuong B')]
        self.assertEqual(spans_to_fields(self.TEXT, spans)['street'], 'Phuong B')

    def test_combine_fills_only_empty(self):
        primary = dict(province='P', district='', ward='W', house='', street='S')
        fallback = dict(province='X', district='D', ward='Y', house='1', street='Z')
        self.assertEqual(combine_fields(primary, fallback),
                         dict(province='P', district='D', ward='W', house='1', street='S'))


if __name__ == '__main__':
    unittest.main()
