"""Static PNG charts for the README, built from the SQL and model result tables."""
from __future__ import annotations

from pathlib import Path

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from . import config  # noqa: E402

BLUE, RED, GREY = "#257de0", "#d6423f", "#b9c2cc"
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 110,
    "savefig.dpi": 160,
    "font.size": 10,
    "axes.edgecolor": GRID,
    "axes.labelcolor": MUTED,
    "axes.titlecolor": TEXT,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "legend.frameon": False,
})


def _save(fig, out_dir: Path, name: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    return path


def _rate_bars(ax, labels, rates, overall: float, highlight_max: bool = True) -> None:
    """Vertical churn-rate bars; the worst bar is red, the rest blue; a dashed line marks the average."""
    worst = max(rates) if highlight_max else None
    colors = [RED if r == worst else BLUE for r in rates]
    ax.bar(labels, rates, color=colors, width=0.6, edgecolor="white", linewidth=2)
    for i, r in enumerate(rates):
        ax.text(i, r + 0.8, f"{r:.1f}%", ha="center", va="bottom", color=TEXT, fontsize=9)
    ax.axhline(overall, color=MUTED, lw=1, ls="--")
    ax.text(len(labels) - 0.5, overall + 0.8, f"all customers {overall:.1f}%", ha="right", color=MUTED, fontsize=8)
    ax.set_ylabel("Churn rate (%)")
    ax.set_ylim(0, max(rates) * 1.18)
    ax.grid(axis="x", visible=False)


def contract(df: pd.DataFrame, overall: float, out_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7, 4))
    _rate_bars(ax, list(df["contract"]), list(df["churn_rate_pct"]), overall)
    m2m = df.set_index("contract").loc["Month-to-month"]
    ax.set_title(f"Month-to-month customers churn most: {m2m['churn_rate_pct']:.0f}%,\n"
                 f"and they are {m2m['churner_share_pct']:.0f}% of all churners")
    return _save(fig, out_dir, "01_churn_by_contract")


def tenure(df: pd.DataFrame, overall: float, out_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7.5, 4))
    labels = [b.replace(" months", "") + "\nmonths" for b in df["tenure_band"]]
    _rate_bars(ax, labels, list(df["churn_rate_pct"]), overall)
    first = df.iloc[0]
    ax.set_title(f"Churn is highest in the first 6 months ({first['churn_rate_pct']:.0f}%)\n"
                 f"and falls steadily with tenure")
    return _save(fig, out_dir, "02_churn_by_tenure")


def contract_tenure_heatmap(df: pd.DataFrame, out_dir: Path) -> Path:
    pivot = df.pivot(index="contract", columns="tenure_band", values="churn_rate_pct")
    counts = df.pivot(index="contract", columns="tenure_band", values="customers")
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    im = ax.imshow(pivot.to_numpy(), cmap="Blues", vmin=0, vmax=60, aspect="auto")
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            v, n = pivot.iat[i, j], counts.iat[i, j]
            if pd.isna(v):
                ax.text(j, i, "no customers", ha="center", va="center", color=MUTED, fontsize=8)
                continue
            ax.text(j, i, f"{v:.0f}%\n(n={int(n)})", ha="center", va="center", fontsize=8.5,
                    color="white" if v > 35 else TEXT)
    ax.set_xticks(range(pivot.shape[1]), [c.replace(" months", "") + " mo" for c in pivot.columns])
    ax.set_yticks(range(pivot.shape[0]), pivot.index)
    ax.grid(False)
    fig.colorbar(im, ax=ax, label="Churn rate (%)", fraction=0.03)
    m2m = pivot.loc["Month-to-month"]
    ax.set_title(f"Tenure matters most on month-to-month: {m2m.iloc[0]:.0f}% churn in the first 6 months,\n"
                 f"{m2m.iloc[-1]:.0f}% after 4+ years. One- and two-year contracts stay low at every tenure")
    return _save(fig, out_dir, "03_contract_x_tenure")


def addons(df: pd.DataFrame, out_dir: Path) -> Path:
    df = df.sort_values("gap_pct_points")
    nice = {"tech_support": "Tech support", "streaming_tv": "Streaming TV"}
    names = [nice.get(s, s.replace("_", " ").capitalize()) for s in df["service"]]
    y = range(len(df))
    fig, ax = plt.subplots(figsize=(8, 4))
    for i, (_, r) in enumerate(df.iterrows()):
        ax.plot([r["churn_rate_with_pct"], r["churn_rate_without_pct"]], [i, i], color=GREY, lw=2, zorder=1)
    ax.scatter(df["churn_rate_without_pct"], y, color=RED, s=60, zorder=2, label="Without the add-on")
    ax.scatter(df["churn_rate_with_pct"], y, color=BLUE, s=60, zorder=2, label="With the add-on")
    ax.set_yticks(list(y), names)
    ax.set_xlabel("Churn rate among internet customers (%)")
    ax.set_xlim(0, max(df["churn_rate_without_pct"].max(), df["churn_rate_with_pct"].max()) * 1.15)
    ax.legend(loc="lower right")
    ax.set_title("Security and support add-ons go with much lower churn;\nstreaming add-ons do not")
    return _save(fig, out_dir, "04_addon_services")


def payment(df: pd.DataFrame, overall: float, out_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7.5, 4))
    labels = [m.replace(" (automatic)", "\n(automatic)") for m in df["payment_method"]]
    _rate_bars(ax, labels, list(df["churn_rate_pct"]), overall)
    ax.set_title("Electronic-check payers churn at about 3x the rate\nof automatic payers")
    return _save(fig, out_dir, "05_churn_by_payment")


def lost_revenue_segments(df: pd.DataFrame, out_dir: Path, top: int = 8) -> Path:
    d = df.head(top).iloc[::-1]
    labels = [f"{r.contract} | {r.internet_service} | {'auto-pay' if r.auto_pay == 'Yes' else 'manual pay'}"
              for r in d.itertuples()]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    colors = [RED if r <= 1 else BLUE for r in d["rank"]]
    ax.barh(labels, d["churned_monthly_revenue"], color=colors, height=0.6, edgecolor="white", linewidth=2)
    for i, r in enumerate(d.itertuples()):
        ax.text(r.churned_monthly_revenue, i, f"  ${r.churned_monthly_revenue:,.0f} ({r.lost_revenue_share_pct:.0f}%)",
                va="center", color=TEXT, fontsize=8.5)
    ax.set_xlim(0, d["churned_monthly_revenue"].max() * 1.3)
    ax.set_xlabel("Monthly revenue lost to churn")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _p: f"${v / 1000:,.0f}K"))
    ax.grid(axis="y", visible=False)
    first = df.iloc[0]
    ax.set_title(f"One segment ({first['customer_share_pct']:.0f}% of customers) accounts for "
                 f"{first['lost_revenue_share_pct']:.0f}% of lost revenue")
    return _save(fig, out_dir, "06_lost_revenue_segments")


def odds_ratios(df: pd.DataFrame, out_dir: Path) -> Path:
    d = df.sort_values("odds_ratio")
    fig, ax = plt.subplots(figsize=(10, 6.4))
    colors = [RED if v > 1 else BLUE for v in d["odds_ratio"]]
    ax.barh(d["label"], d["odds_ratio"] - 1, left=1, color=colors, height=0.6, edgecolor="white", linewidth=1)
    ax.axvline(1, color=MUTED, lw=1)
    ax.set_xscale("log")
    ticks = [0.4, 0.5, 0.7, 1, 1.5, 2, 3, 4]
    ax.set_xticks(ticks, [f"{t:g}x" for t in ticks])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xlabel("Odds ratio (log scale). Above 1x = higher churn odds, below 1x = lower,\n"
                  "holding every other feature in the model fixed")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", labelsize=8.5)
    ax.set_title("Churn model: what goes with churn\n(associations, not causes)")
    return _save(fig, out_dir, "07_model_odds_ratios")


def gains(df: pd.DataFrame, out_dir: Path) -> Path:
    x = [0] + [d * 10 for d in df["risk_decile"]]
    y = [0] + list(df["cumulative_churner_capture_pct"])
    fig, ax = plt.subplots(figsize=(6.5, 4.4))
    ax.plot(x, y, color=BLUE, lw=2, marker="o", ms=5, label="Model (out-of-fold scores)")
    ax.plot([0, 100], [0, 100], color=GREY, lw=1.5, ls="--", label="Random order")
    top2 = df.set_index("risk_decile").loc[2, "cumulative_churner_capture_pct"]
    ax.annotate(f"top 20% riskiest customers\ncontain {top2:.0f}% of churners", xy=(20, top2), xytext=(32, top2 - 22),
                arrowprops={"arrowstyle": "-", "color": MUTED}, color=TEXT, fontsize=9)
    ax.set_xlabel("Customers contacted, riskiest first (%)")
    ax.set_ylabel("Churners reached (%)")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 102)
    ax.legend(loc="lower right")
    ax.set_title("Cumulative gains: the model finds churners\nfar faster than random")
    return _save(fig, out_dir, "08_model_gains")


def make_all(results: dict[str, pd.DataFrame], out_dir: Path = config.FIGURES_DIR) -> list[Path]:
    overall = float(results["01_overall_kpis"]["churn_rate_pct"].iloc[0])
    return [
        contract(results["02_churn_by_contract"], overall, out_dir),
        tenure(results["03_churn_by_tenure"], overall, out_dir),
        contract_tenure_heatmap(results["09_contract_tenure_matrix"], out_dir),
        addons(results["06_addon_services"], out_dir),
        payment(results["05_churn_by_payment_method"], overall, out_dir),
        lost_revenue_segments(results["11_lost_revenue_segments"], out_dir),
        odds_ratios(results["model_coefficients"], out_dir),
        gains(results["12_model_lift_by_decile"], out_dir),
    ]
