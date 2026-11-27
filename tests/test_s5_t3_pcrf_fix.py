import unittest

from src.evaluation.s5_t3_pcrf_fix import alley_span_kind, house_from_alley_span, spans_to_fields_fixed


def spans(text, parts):
    out = []
    for label, frag in parts:
        i = text.index(frag)
        out.append({'start': i, 'end': i + len(frag), 'label': label})
    return out


class PcrfFixTests(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(alley_span_kind('12/3A'), 'HOUSE_ONLY')
        self.assertEqual(alley_span_kind('số 8-10'), 'HOUSE_ONLY')
        self.assertEqual(alley_span_kind('số nhà 5'), 'HOUSE_ONLY')
        self.assertEqual(alley_span_kind('số 8 ngõ 6'), 'HOUSE_THEN_ALLEY')
        self.assertEqual(alley_span_kind('ngõ 6'), 'ALLEY_FIRST')
        self.assertEqual(alley_span_kind('tổ 4'), 'OTHER')

    def test_house_extraction(self):
        self.assertEqual(house_from_alley_span('số 8 ngõ 6'), 'số 8')
        self.assertEqual(house_from_alley_span('ngõ 6'), '')
        self.assertEqual(house_from_alley_span('tòa nhà số 3'), '')

    def test_fallback_only_without_sonha(self):
        t = '12 Phố A, phường B'
        sp = spans(t, [('Ngo/Hem', '12'), ('TenDuong', 'Phố A'), ('PhuongXa', 'phường B')])
        self.assertEqual(spans_to_fields_fixed(t, sp)['house'], '12')
        t2 = 'Số 9 12 Phố A'
        sp2 = spans(t2, [('SoNha', 'Số 9'), ('Ngo/Hem', '12'), ('TenDuong', 'Phố A')])
        self.assertEqual(spans_to_fields_fixed(t2, sp2)['house'], 'Số 9')

    def test_house_then_alley_span(self):
        t = 'Số 8 ngõ 6 Phố A'
        sp = spans(t, [('Ngo/Hem', 'Số 8 ngõ 6'), ('TenDuong', 'Phố A')])
        self.assertEqual(spans_to_fields_fixed(t, sp)['house'], 'Số 8')


if __name__ == '__main__':
    unittest.main()
