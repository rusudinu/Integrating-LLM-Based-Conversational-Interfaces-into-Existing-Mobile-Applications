"""Statistical analysis of responses_anonymized.csv (GUI vs chat mode survey).

Usage: python3 analyze.py <responses.csv>
The individual responses are not published (see the README); summary.md is this script's output.
Needs numpy and scipy only.
"""
import csv
import itertools
import math
import sys

import numpy as np
from scipy import stats

USEFUL = {"Much less useful": 1, "Less useful": 2, "About the same": 3, "More useful": 4, "Much more useful": 5}
# Short labels for the 11 closed items, in column order (UI cols 12-22, chat cols 32-42).
ITEMS = ["understanding", "accuracy", "motivation", "usefulness", "prefer_more", "cognitive_load",
         "confidence(*)", "ease_nav(*)", "willing_other", "likely_standard", "complexity_limits"]
RNG = np.random.default_rng(42)


def load(path):
    rows = list(csv.reader(open(path, encoding="utf-8-sig")))[1:]
    num = lambda c: USEFUL.get(c, None) if c in USEFUL else (int(c) if c.strip() else None)
    ui = [[num(c) for c in r[12:23]] for r in rows if r[12].strip()]
    chat = [[num(c) for c in r[32:43]] for r in rows if r[32].strip()]
    both = [i for i, r in enumerate(rows) if r[12].strip() and r[32].strip()]
    return rows, np.array(ui, float), np.array(chat, float), both


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def boot_mean_ci(x, b=10000):
    m = RNG.choice(x, (b, len(x))).mean(axis=1)
    return np.percentile(m, [2.5, 97.5])


def cronbach(m):
    k = m.shape[1]
    return k / (k - 1) * (1 - m.var(axis=0, ddof=1).sum() / m.sum(axis=1).var(ddof=1))


def cliffs_delta(a, b):
    return sum(int(x > y) - int(x < y) for x, y in itertools.product(a, b)) / (len(a) * len(b))


def holm(ps):
    order = np.argsort(ps)
    adj = np.empty(len(ps))
    run = 0
    for rank, i in enumerate(order):
        run = max(run, (len(ps) - rank) * ps[i])
        adj[i] = min(1, run)
    return adj


def describe(name, m):
    n = len(m)
    print(f"\n## {name} (n={n})")
    print("item | mean | SD | 95% CI mean (bootstrap) | median | IQR | 1/2/3/4/5 | top-2 % [Wilson 95%] | bottom-2 %")
    for j, it in enumerate(ITEMS):
        x = m[:, j]
        lo, hi = boot_mean_ci(x)
        q1, q3 = np.percentile(x, [25, 75])
        dist = "/".join(str(int((x == v).sum())) for v in range(1, 6))
        k = int((x >= 4).sum())
        wl, wh = wilson(k, n)
        print(f"{it} | {x.mean():.2f} | {x.std(ddof=1):.2f} | {lo:.2f}-{hi:.2f} | {np.median(x):.0f} | {q1:.0f}-{q3:.0f} | "
              f"{dist} | {100*k/n:.1f} [{100*wl:.1f}-{100*wh:.1f}] | {100*(x<=2).sum()/n:.1f}")


def compare(ui, chat, label):
    print(f"\n## GUI vs chat, {label} (n={len(ui)} vs {len(chat)})")
    print("item | mean GUI | mean chat | U | p | p Holm | Cliff's delta | Fisher p (top-2)")
    ps, out = [], []
    for j, it in enumerate(ITEMS):
        a, b = ui[:, j], chat[:, j]
        u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
        ka, kb = int((a >= 4).sum()), int((b >= 4).sum())
        fp = stats.fisher_exact([[ka, len(a) - ka], [kb, len(b) - kb]])[1]
        ps.append(p)
        out.append((it, a.mean(), b.mean(), u, p, cliffs_delta(a, b), fp))
    for (it, ma, mb, u, p, d, fp), ph in zip(out, holm(np.array(ps))):
        print(f"{it} | {ma:.2f} | {mb:.2f} | {u:.0f} | {p:.3f} | {ph:.3f} | {d:+.2f} | {fp:.3f}")


def main(path):
    rows, ui, chat, both = load(path)
    n = len(rows)
    print(f"responses={n}, GUI section filled={len(ui)}, chat section filled={len(chat)}, filled both={len(both)}")
    print(f"missing closed answers: GUI={int(np.isnan(ui).sum())}, chat={int(np.isnan(chat).sum())}")
    for label, k in (("whole sample", n), ("GUI", len(ui)), ("chat", len(chat))):
        print(f"worst-case margin of error at 95%, {label} n={k}: +/-{100*1.96*math.sqrt(.25/k):.1f} pp")
    print(f"n needed for +/-5 pp: {math.ceil(1.96**2*.25/.05**2)}, for +/-10 pp: {math.ceil(1.96**2*.25/.10**2)}")

    describe("GUI mode", ui)
    describe("Chat mode", chat)

    # Internal consistency. Negatively worded items (cognitive_load, complexity_limits) are reversed.
    # confidence and ease_nav have a reversed printed scale; alpha is reported with and without flipping them.
    for name, m in (("GUI", ui), ("chat", chat)):
        r = m.copy()
        r[:, [5, 10]] = 6 - r[:, [5, 10]]
        f = r.copy()
        f[:, [6, 7]] = 6 - f[:, [6, 7]]
        core = [0, 1, 2, 3]
        print(f"\nCronbach alpha {name}: 11 items as coded={cronbach(r):.2f}, with confidence/ease flipped={cronbach(f):.2f}, "
              f"4 core perception items={cronbach(m[:, core]):.2f}")
        rho = stats.spearmanr(m).statistic
        print(f"Spearman rho, {name}: confidence~accuracy={rho[6,1]:+.2f}, confidence~understanding={rho[6,0]:+.2f}, "
              f"ease_nav~cognitive_load={rho[7,5]:+.2f}, ease_nav~accuracy={rho[7,1]:+.2f}")
        for j in range(11):
            w, p = stats.shapiro(m[:, j])
            if p >= .05:
                print(f"  Shapiro-Wilk does not reject normality for {ITEMS[j]} (p={p:.3f})")

    compare(ui, chat, "all answers")
    rows_ui = [i for i, r in enumerate(rows) if r[12].strip()]
    rows_ch = [i for i, r in enumerate(rows) if r[32].strip()]
    keep_ui = np.array([i not in both for i in rows_ui])
    keep_ch = np.array([i not in both for i in rows_ch])
    compare(ui[keep_ui], chat[keep_ch], "sensitivity: the double respondents removed")

    # Power: smallest standardized difference detectable with these group sizes (two-sided, alpha .05, power .80),
    # normal approximation with the 0.955 asymptotic relative efficiency of Mann-Whitney.
    za, zb = 1.96, 0.8416
    n1, n2 = len(ui), len(chat)
    d = (za + zb) * math.sqrt(1 / n1 + 1 / n2) / math.sqrt(0.955)
    print(f"\nminimum detectable effect now: d={d:.2f}")
    for target in (0.8, 0.5, 0.3):
        print(f"n per group for d={target}: {math.ceil(2*((za+zb)/target)**2/0.955)}")
    print(f"Bonferroni alpha for 11 tests: {0.05/11:.4f}")


if __name__ == "__main__":
    main(sys.argv[1])
