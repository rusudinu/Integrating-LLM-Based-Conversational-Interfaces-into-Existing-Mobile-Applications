"""Small, dependency-free statistics shared by the scoring scripts."""
import math
import random


def wilson(k, n, z=1.96):
    """Wilson 95% interval for k successes out of n, as fractions."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def cluster_bootstrap(groups, b=5000, seed=7):
    """95% interval of the pooled mean when observations are clustered.

    groups maps a cluster (an intent, whose repeats and languages are not
    independent) to its list of 0/1 outcomes; clusters are resampled.
    """
    keys = list(groups)
    if not keys:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    sums = [(sum(groups[k]), len(groups[k])) for k in keys]
    means = []
    for _ in range(b):
        s = n = 0
        for _ in keys:
            gs, gn = sums[rng.randrange(len(keys))]
            s += gs
            n += gn
        means.append(s / n)
    means.sort()
    return (means[int(0.025 * b)], means[int(0.975 * b) - 1])


def mcnemar_exact(b, c):
    """Two-sided exact McNemar p-value from the discordant counts b and c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def percentile(values, q):
    if not values:
        return float("nan")
    values = sorted(values)
    i = (len(values) - 1) * q
    lo, hi = math.floor(i), math.ceil(i)
    return values[lo] + (values[hi] - values[lo]) * (i - lo)


def pct(x):
    return f"{100 * x:.1f}"
