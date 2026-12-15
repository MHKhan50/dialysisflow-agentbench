"""Figures 2 and 3: placement against plan feasibility for every policy (Table 1), and the cohort gap across the
transport sensitivity grid (results/sensitivity_summary.csv).

  python paper/make_extra_figures.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "figures"
BLUE, YELLOW, RED, GREEN, GREY = "#1f5fbf", "#e3a800", "#d62728", "#5fa65a", "#7f7f7f"
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False})

# Table 1: policy -> (placed %, cohort gap, feasible %, family)
TABLE1 = {"List-order greedy": (83.3, 15.5, 100, "central"), "Most-constrained greedy": (83.6, 16.9, 100, "central"),
          "Independent units": (70.4, 11.8, 52.2, "separate"), "Independent units + gate": (67.6, 16.4, 100, "separate"),
          "Quota units": (66.6, 28.7, 100, "separate"), "Repeated independent units": (85.4, 8.1, 36.4, "separate"),
          "Coordinated units": (83.0, 16.0, 100, "ledger"), "Throughput optimum": (83.6, 13.8, 100, "optimum"),
          "Fairness-first optimum": (83.6, 10.0, 100, "optimum")}
COL = {"central": YELLOW, "separate": RED, "ledger": GREEN, "optimum": BLUE}
LAB = {"central": "central greedy", "separate": "units decide separately", "ledger": "shared ledger",
       "optimum": "exact optimum"}


def placed_feasible():
    names = list(TABLE1)
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 3.2), dpi=200, sharey=True)
    cols = [("displaced patients placed (%)", 0, (60, 90)), ("cohort gap (points)", 1, (0, 32)),
            ("plans within the transport fleet (%)", 2, (0, 105))]
    for ax, (title, k, lim) in zip(axes, cols):
        for i, n in enumerate(names):
            v, fam = TABLE1[n][k], TABLE1[n][3]
            ax.barh(i, v, color=COL[fam], height=0.65)
            ax.text(v + (lim[1] - lim[0]) * 0.02, i, f"{v:.1f}" if k < 2 else f"{v:g}", va="center", fontsize=7)
        ax.set_xlim(*lim); ax.set_xlabel(title, fontsize=8); ax.grid(axis="x", alpha=0.3)
    axes[0].set_yticks(range(len(names)), names, fontsize=7.5); axes[0].invert_yaxis()
    from matplotlib.patches import Patch
    fig.legend([Patch(color=c) for c in COL.values()], [LAB[f] for f in COL], ncol=4, fontsize=7.5, frameon=False,
               loc="upper center")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(OUT / "fig_placed_feasible.png"); fig.savefig(OUT / "fig_placed_feasible.pdf")


def sensitivity():
    d = pd.read_csv(ROOT / "results" / "sensitivity_summary.csv")
    pol = [("most_constrained_greedy", "most-constrained greedy", YELLOW), ("coordinated_units", "coordinated units", GREEN),
           ("optimal_throughput", "throughput optimum", RED), ("optimal_fair", "fairness-first optimum", BLUE)]
    shares = sorted(d.transport_share.unique())
    fig, axes = plt.subplots(1, len(shares), figsize=(7.2, 2.8), dpi=200, sharey=True)
    for ax, sh in zip(axes, shares):
        for key, lab, c in pol:
            g = d[(d.transport_share == sh) & (d.policy == key)].sort_values("fleet_factor")
            ax.plot(g.fleet_factor, 100 * g.cohort_gap, "o-", color=c, lw=1.6, ms=4, label=lab)
        ax.set_title(f"{int(round(100 * sh))}% need transport", fontsize=8.5)
        ax.set_xticks([0.5, 1.0, 1.5], ["x0.5", "x1.0", "x1.5"]); ax.set_xlabel("fleet size")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("cohort gap (points)")
    axes[-1].legend(fontsize=7, frameon=False)
    fig.tight_layout(); fig.savefig(OUT / "fig_sensitivity.png"); fig.savefig(OUT / "fig_sensitivity.pdf")


if __name__ == "__main__":
    placed_feasible(); sensitivity(); print("wrote figures")
