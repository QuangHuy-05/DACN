"""A5c: take the house number from PhoBERT-CRF Ngo/Hem spans when no SoNha span exists; pure functions."""
import re

from src.evaluation.s5_t3_pcrf import spans_to_fields

ALLEY_WORD = r'(?:ngõ|ngo|ngách|ngach|hẻm|hem|kiệt|kiet)'
NUMBER = r'\d+[A-Za-z]?(?:\s*[/\-–]\s*\d+[A-Za-z]?)*'
PREFIX = r'(?:số\s*nhà\s*|số\s*)?'
HOUSE_ONLY = re.compile(rf'^{PREFIX}({NUMBER})$', re.IGNORECASE)
HOUSE_THEN_ALLEY = re.compile(rf'^({PREFIX}{NUMBER})\s*[,]?\s+{ALLEY_WORD}\b.*$', re.IGNORECASE)
ALLEY_WORD_RE = re.compile(rf'\b{ALLEY_WORD}\b', re.IGNORECASE)


def alley_span_kind(text):
    """HOUSE_ONLY, HOUSE_THEN_ALLEY (number first, then alley word), ALLEY_FIRST, or OTHER."""
    t = text.strip()
    if HOUSE_ONLY.match(t) and not ALLEY_WORD_RE.search(t): return 'HOUSE_ONLY'
    if HOUSE_THEN_ALLEY.match(t): return 'HOUSE_THEN_ALLEY'
    if ALLEY_WORD_RE.search(t): return 'ALLEY_FIRST'
    return 'OTHER'


def house_from_alley_span(text):
    t = text.strip()
    m = HOUSE_ONLY.match(t)
    if m and not ALLEY_WORD_RE.search(t): return t
    m = HOUSE_THEN_ALLEY.match(t)
    if m: return m.group(1).strip()
    return ''


def spans_to_fields_fixed(text, spans):
    """A5b mapping; if no SoNha text, the leftmost Ngo/Hem span that is a house number (or starts with one) fills house."""
    result = spans_to_fields(text, spans)
    if result['house']: return result
    for s in sorted(spans, key=lambda s: (s['start'], s['end'])):
        if s['label'] == 'Ngo/Hem':
            h = house_from_alley_span(text[s['start']:s['end']])
            if h:
                result['house'] = h
                break
    return result
