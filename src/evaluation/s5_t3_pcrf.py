"""A5b: map PhoBERT-CRF spans to the A5 rule fields; pure functions, no model code."""
from src.evaluation.t2_lookup import fields_from_spans

FIELDS = ('province', 'district', 'ward', 'house', 'street')


def spans_to_fields(text, spans):
    """Same field mapping as A5 (rightmost admin span; last SoNha / TenDuong span), text cut by offsets."""
    with_text = [dict(s, text=text[s['start']:s['end']]) for s in spans]
    result = fields_from_spans(with_text)
    result['house'], result['street'] = '', ''
    for span in sorted(with_text, key=lambda s: (s['start'], s['end'])):
        if span['label'] == 'SoNha': result['house'] = span['text'].strip()
        if span['label'] == 'TenDuong': result['street'] = span['text'].strip()
    return result


def combine_fields(primary, fallback):
    """Per-field: primary value, or the fallback value when the primary one is empty."""
    return {k: (primary.get(k) or '').strip() or (fallback.get(k) or '').strip() for k in FIELDS}
