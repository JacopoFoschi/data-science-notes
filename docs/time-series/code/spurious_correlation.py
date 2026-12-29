"""
Spurious correlation between independent random walks
-----------------------------------------------------
Demonstrates that two independent random walks (no causal link, no shared driver)
typically exhibit high |correlation| in their levels — and that differencing
reveals the absence of any real relationship.

Three panels:
  1. Six example pairs of independent random walks, each annotated with its
     sample correlation. Most will show striking apparent co-movement.
  2. Distribution of correlations over many simulated pairs:
        - Random walks (levels): correlations spread broadly across [-1, 1].
        - White noise (stationary): correlations tightly concentrated near 0.
        - Random walks after differencing: also concentrated near 0.
  3. One example pair shown both in levels and after differencing,
     with their correlations side-by-side.
"""

from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

# figures are written to ../img, next to the notes that embed them
OUT_DIR = Path(__file__).resolve().parent.parent / "img"
OUT_DIR.mkdir(exist_ok=True)

rng = np.random.default_rng(seed=7)

T = 500          # length of each series
N_SIMS = 5000    # number of simulated pairs for the histogram

def random_walk(n, rng):
    """Standard Gaussian random walk of length n, starting at 0."""
    return np.cumsum(rng.standard_normal(n))

def corr(a, b):
    return float(np.corrcoef(a, b)[0, 1])


# ---------------------------------------------------------------------------
# Panel 1: six example pairs of independent random walks
# ---------------------------------------------------------------------------
fig1, axes = plt.subplots(2, 3, figsize=(14, 7))
fig1.suptitle(
    "Six pairs of INDEPENDENT random walks — note the apparent co-movement",
    fontsize=13, fontweight="bold",
)

# draw many candidate pairs, then pick 6 with high |correlation| to illustrate
# the typical spurious-correlation case (which occurs ~40% of the time)
candidates = []
for _ in range(200):
    x = random_walk(T, rng)
    y = random_walk(T, rng)
    candidates.append((corr(x, y), x, y))

# sort by |r| descending, take the top 6 — these are the visually striking ones
candidates.sort(key=lambda t: -abs(t[0]))
chosen = candidates[:6]

for ax, (r, x, y) in zip(axes.flat, chosen):
    ax.plot(x, label="series A", linewidth=1.4)
    ax.plot(y, label="series B", linewidth=1.4)
    ax.set_title(f"correlation = {r:+.2f}", fontsize=11)
    ax.legend(loc="best", fontsize=8)
    ax.grid(alpha=0.3)

fig1.tight_layout()
fig1.savefig(OUT_DIR / "01_example_pairs.png", dpi=130, bbox_inches="tight")


# ---------------------------------------------------------------------------
# Panel 2: distribution of correlations across many simulated pairs
# ---------------------------------------------------------------------------
rw_corrs   = np.empty(N_SIMS)   # random walks, levels
wn_corrs   = np.empty(N_SIMS)   # white noise (stationary baseline)
diff_corrs = np.empty(N_SIMS)   # random walks after differencing

for i in range(N_SIMS):
    x = random_walk(T, rng)
    y = random_walk(T, rng)
    rw_corrs[i]   = corr(x, y)
    diff_corrs[i] = corr(np.diff(x), np.diff(y))
    wn_corrs[i]   = corr(rng.standard_normal(T), rng.standard_normal(T))

fig2, ax = plt.subplots(figsize=(11, 6))
bins = np.linspace(-1, 1, 60)
ax.hist(rw_corrs,   bins=bins, alpha=0.55, label="random walks (levels)",          color="#d62728")
ax.hist(diff_corrs, bins=bins, alpha=0.55, label="random walks (1st differences)", color="#2ca02c")
ax.hist(wn_corrs,   bins=bins, alpha=0.55, label="independent white noise",        color="#1f77b4")
ax.axvline(0, color="black", linewidth=0.8)
ax.set_xlabel("sample correlation between two INDEPENDENT series")
ax.set_ylabel("frequency")
ax.set_title(
    f"Distribution of correlations over {N_SIMS} independent pairs (T = {T})",
    fontsize=12, fontweight="bold",
)
ax.legend()
ax.grid(alpha=0.3)

# annotate fraction of |r| > 0.5 for each
for label, arr, color in [
    ("random walks",   rw_corrs,   "#d62728"),
    ("differenced",    diff_corrs, "#2ca02c"),
    ("white noise",    wn_corrs,   "#1f77b4"),
]:
    frac = np.mean(np.abs(arr) > 0.5)
    print(f"P(|r| > 0.5) for {label:14s}: {frac:.1%}")

fig2.tight_layout()
fig2.savefig(OUT_DIR / "02_correlation_distributions.png", dpi=130, bbox_inches="tight")


# ---------------------------------------------------------------------------
# Panel 3: one pair, levels vs. differences
# ---------------------------------------------------------------------------
# pick a pair with visibly high correlation in levels for the demo
while True:
    x = random_walk(T, rng)
    y = random_walk(T, rng)
    r_lvl = corr(x, y)
    if abs(r_lvl) > 0.85:
        break

dx, dy = np.diff(x), np.diff(y)
r_dif = corr(dx, dy)

fig3, (ax_l, ax_d) = plt.subplots(1, 2, figsize=(14, 5))

ax_l.plot(x, label="series A", linewidth=1.4)
ax_l.plot(y, label="series B", linewidth=1.4)
ax_l.set_title(f"LEVELS — correlation = {r_lvl:+.2f}  (looks strongly related)", fontweight="bold")
ax_l.legend(); ax_l.grid(alpha=0.3)

ax_d.plot(dx, label="ΔA", linewidth=0.8)
ax_d.plot(dy, label="ΔB", linewidth=0.8, alpha=0.8)
ax_d.set_title(f"DIFFERENCES — correlation = {r_dif:+.2f}  (relationship vanishes)", fontweight="bold")
ax_d.legend(); ax_d.grid(alpha=0.3)

fig3.suptitle("Same pair, before and after differencing", fontsize=13)
fig3.tight_layout()
fig3.savefig(OUT_DIR / "03_levels_vs_differences.png", dpi=130, bbox_inches="tight")

print(f"\nDone. Three figures saved to {OUT_DIR}")

