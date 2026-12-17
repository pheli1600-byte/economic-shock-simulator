"""Command-line report: run the preset scenarios and save charts.

Run with:  python run_scenarios.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from shocksim import Params, impulse_response, policy_tradeoff

OUT = Path(__file__).resolve().parent / "docs"
SCENARIOS = {
    "Surprise 1-point rate hike": {"monetary": 1.0},
    "Supply shock (+2 pp inflation)": {"cost_push": 2.0},
    "Demand boom (+1% of GDP)": {"demand": 1.0},
}


def main() -> None:
    p = Params()
    OUT.mkdir(exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharex=True)
    for name, shock in SCENARIOS.items():
        irf = impulse_response(p, shock, quarters=12)
        print(f"\n{name}\n" + irf.head(4).round(3).to_string(index=False))
        axes[0].plot(irf["quarter"], irf["output_gap_pct"], marker="o", ms=3, label=name)
        axes[1].plot(irf["quarter"], irf["inflation_annual_pct"], marker="o", ms=3)
        axes[2].plot(irf["quarter"], irf["policy_rate_annual_pct"], marker="o", ms=3)
    for ax, title in zip(axes, ["Output gap (%)", "Inflation (pp, annual)", "Policy rate (pp, annual)"]):
        ax.axhline(0, color="gray", lw=0.8)
        ax.set_title(title)
        ax.set_xlabel("Quarters after shock")
        ax.grid(alpha=0.3)
    fig.legend(loc="lower center", ncol=3, fontsize=9, frameon=False)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT / "impulse_responses.png", dpi=150)

    fig2, ax = plt.subplots(figsize=(6, 4))
    for shock, label in [("cost_push", "Supply shock"), ("demand", "Demand shock")]:
        t = policy_tradeoff(p, shock, 1.0)
        ax.plot(t["inflation_loss"], t["output_loss"], marker="o", ms=3, label=label)
    ax.set_xlabel("Inflation volatility")
    ax.set_ylabel("Output volatility")
    ax.set_title("Tougher central bank (higher phi_pi): moving left")
    ax.legend()
    ax.grid(alpha=0.3)
    fig2.tight_layout()
    fig2.savefig(OUT / "policy_tradeoff.png", dpi=150)
    print(f"\nSaved charts to {OUT}")


if __name__ == "__main__":
    main()
