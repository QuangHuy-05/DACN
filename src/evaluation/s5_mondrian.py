"""Fixed, label-independent strata and conservative Mondrian decision rules."""
from math import exp, lgamma, log, log1p


def cp_lower(successes, n, alpha=.05):
    """One-sided Clopper–Pearson lower bound, via exact binomial tail."""
    if not 0 <= successes <= n or n < 0 or not 0 < alpha < 1:
        raise ValueError('Invalid binomial parameters')
    if not n or not successes:
        return 0.0
    if successes == n:
        return alpha ** (1 / n)
    def tail(p):
        return sum(exp(lgamma(n + 1) - lgamma(i + 1) - lgamma(n - i + 1)
                       + i * log(p) + (n - i) * log1p(-p))
                   for i in range(successes, n + 1))
    low, high = 0., 1.
    for _ in range(60):
        mid = (low + high) / 2
        if tail(mid) < alpha:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def answer_keys(answer):
    if answer['answered']:
        return [tuple(answer['key'])]
    return [tuple(k) for k in answer['set_keys']]


def stratum(answer):
    keys = answer_keys(answer)
    if not keys:
        return None
    mode = 'single' if len(keys) == 1 else 'set'
    source = answer['source']
    branch = 'singleton' if mode == 'single' and not answer['answered'] else (
        source if source in ('STREET', 'PLACE', 'B1-BLOCK') else 'other')
    return mode + ':' + branch


def choose_extra(keys, candidates, scores):
    used = set(map(tuple, keys))
    choices = [(float(score), tuple(key)) for key, score in zip(candidates, scores)
               if tuple(key) not in used and float(score) > 0]
    if not choices:
        return None
    best = max(score for score, _ in choices)
    winners = [key for score, key in choices if score == best]
    return winners[0] if len(winners) == 1 else None


def decide(answer, lower, extra):
    keys = answer_keys(answer)
    if not keys:
        return [], 'BASE_ABSTAIN'
    if lower >= (.88 if len(keys) == 1 else .93):
        return keys, 'KEEP'
    if len(keys) <= 2 and extra is not None and tuple(extra) not in keys:
        return keys + [tuple(extra)], 'EXPAND'
    return [], 'ABSTAIN'
