"""Descriptive single-proportion meta-analysis; no model scoring."""
import math
from statistics import NormalDist


def wilson(success, n, confidence=0.95, one_sided=False):
    if n <= 0 or not 0 <= success <= n:
        raise ValueError('invalid binomial counts')
    z = NormalDist().inv_cdf(confidence if one_sided else (1 + confidence) / 2)
    p = success / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n))/d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return max(0., c-h), min(1., c+h)


def _beta_fraction(a, b, x):
    qab, qap, qam = a+b, a+1, a-1
    c = 1.; d = 1 - qab*x/qap
    d = 1/max(abs(d), 1e-300) * (1 if d >= 0 else -1)
    h = d
    for m in range(1, 10001):
        m2 = 2*m
        aa = m*(b-m)*x/((qam+m2)*(a+m2))
        d = 1+aa*d; d = d if abs(d)>1e-300 else 1e-300
        c = 1+aa/c; c = c if abs(c)>1e-300 else 1e-300
        d = 1/d; h *= d*c
        aa = -(a+m)*(qab+m)*x/((a+m2)*(qap+m2))
        d = 1+aa*d; d = d if abs(d)>1e-300 else 1e-300
        c = 1+aa/c; c = c if abs(c)>1e-300 else 1e-300
        d = 1/d; delta = d*c; h *= delta
        if abs(delta-1) < 3e-14: return h
    raise ArithmeticError('beta continued fraction did not converge')


def _ibeta(x, a, b):
    if x <= 0: return 0.
    if x >= 1: return 1.
    front = math.exp(math.lgamma(a+b)-math.lgamma(a)-math.lgamma(b)+a*math.log(x)+b*math.log1p(-x))
    if x < (a+1)/(a+b+2): return front*_beta_fraction(a,b,x)/a
    return 1-front*_beta_fraction(b,a,1-x)/b


def student_quantile(p, df):
    if not .5 < p < 1 or df <= 0: raise ValueError('invalid t quantile')
    lo, hi = 0., 1.
    def cdf(t): return 1-.5*_ibeta(df/(df+t*t), df/2, .5)
    while cdf(hi) < p: hi *= 2
    for _ in range(100):
        mid = (lo+hi)/2
        if cdf(mid) < p: lo = mid
        else: hi = mid
    return (lo+hi)/2


def random_effects(counts):
    """DL logit, HK CI, t(k-2) prediction; 0.5 correction only at boundary."""
    if len(counts) < 3: raise ValueError('need at least three sources')
    y, variances = [], []
    for success, n in counts:
        if n <= 0 or not 0 <= success <= n: raise ValueError('invalid counts')
        a, b = float(success), float(n-success)
        if not a or not b: a += .5; b += .5
        y.append(math.log(a/b)); variances.append(1/a+1/b)
    weights = [1/v for v in variances]
    fixed = sum(w*z for w,z in zip(weights,y))/sum(weights)
    q = sum(w*(z-fixed)**2 for w,z in zip(weights,y))
    k = len(y); c = sum(weights)-sum(w*w for w in weights)/sum(weights)
    tau2 = max(0., (q-(k-1))/c)
    w = [1/(v+tau2) for v in variances]
    mean = sum(a*b for a,b in zip(w,y))/sum(w)
    se = math.sqrt(1/sum(w))
    hk_scale = sum(a*(b-mean)**2 for a,b in zip(w,y))/(k-1)
    hk_se = se*math.sqrt(hk_scale)
    logistic = lambda x: 1/(1+math.exp(-x))
    t = student_quantile(.975,k-1)
    pred = student_quantile(.975,k-2)*math.sqrt(tau2+hk_se**2)
    return dict(k=k, estimate=logistic(mean), dl_ci=[logistic(mean-1.959963984540054*se),logistic(mean+1.959963984540054*se)],
                hk_ci=[logistic(mean-t*hk_se),logistic(mean+t*hk_se)],
                prediction=[logistic(mean-pred),logistic(mean+pred)], tau2=tau2,
                i2=max(0.,(q-(k-1))/q) if q else 0., q=q, hk_scale=hk_scale)


def sample_size(p0, p1, alpha=.05, power=.8):
    """One-sided one-sample normal approximation with null and alternative SE."""
    if not 0 < p0 < 1 or not 0 < p1 < 1 or p0 == p1: raise ValueError('invalid proportions')
    z0 = NormalDist().inv_cdf(1-alpha); z1 = NormalDist().inv_cdf(power)
    return math.ceil((z0*math.sqrt(p0*(1-p0))+z1*math.sqrt(p1*(1-p1)))**2/(p1-p0)**2)
