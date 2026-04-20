from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

BASE_DIR = Path.home() / "android_ai_recovery"
CSV_PATH = BASE_DIR / "results" / "metrics" / "ai_metrics.csv"

FIG_DIR = BASE_DIR / "results" / "figures"
TABLE_DIR = BASE_DIR / "results" / "tables"
FIG_DIR.mkdir(parents=True, exist_ok=True)
TABLE_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(CSV_PATH)

level_order = ["mild", "moderate", "severe"]
df["level"] = pd.Categorical(df["level"], categories=level_order, ordered=True)

# ---------------------------------
# Summary table: mean PSNR and SSIM
# ---------------------------------
summary = df.groupby("level", observed=True).agg(
    psnr_before=("psnr_before", "mean"),
    psnr_after=("psnr_after", "mean"),
    ssim_before=("ssim_before", "mean"),
    ssim_after=("ssim_after", "mean"),
).round(3).reset_index()

summary["psnr_change"] = (summary["psnr_after"] - summary["psnr_before"]).round(2)
summary["ssim_change"] = (summary["ssim_after"] - summary["ssim_before"]).round(3)

summary.to_csv(TABLE_DIR / "ai_summary_metrics.csv", index=False)

# ---------------------------------
# Usability summary
# ---------------------------------
usability_counts = (
    df.groupby(["level", "usability_after"], observed=True)
      .size()
      .unstack(fill_value=0)
      .reset_index()
)

for col in ["poor", "partial", "usable"]:
    if col not in usability_counts.columns:
        usability_counts[col] = 0

usability_counts = usability_counts[["level", "poor", "partial", "usable"]]
usability_counts["total"] = usability_counts[["poor", "partial", "usable"]].sum(axis=1)

for col in ["poor", "partial", "usable"]:
    usability_counts[f"{col}_pct"] = (
        usability_counts[col] / usability_counts["total"] * 100
    ).round(1)

usability_counts.to_csv(TABLE_DIR / "ai_usability_summary.csv", index=False)

# ---------------------------------
# Global styling
# ---------------------------------
plt.rcParams.update({
    "font.size": 12,
    "axes.titlesize": 16,
    "axes.labelsize": 13,
    "legend.fontsize": 12,
})

# ---------------------------------
# Helper
# ---------------------------------
def label_bars(container, fmt="{:.2f}", fontsize=11):
    ax = plt.gca()
    for bar in container:
        height = bar.get_height()
        ax.annotate(
            fmt.format(height),
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=fontsize
        )

# ---------------------------------
# Figure (a): PSNR
# ---------------------------------
plt.figure(figsize=(9, 5.8))
x = np.arange(len(summary))
width = 0.34

bars1 = plt.bar(x - width/2, summary["psnr_before"], width, label="Before AI", alpha=0.9)
bars2 = plt.bar(x + width/2, summary["psnr_after"], width, label="After AI", alpha=0.9)

plt.xticks(x, summary["level"])
plt.xlabel("Degradation Level")
plt.ylabel("PSNR (dB)")
plt.title("(a) PSNR Comparison Before and After AI Enhancement")
plt.ylim(25, 35)
plt.grid(axis="y", linestyle="--", alpha=0.35)
plt.legend()

label_bars(bars1)
label_bars(bars2)

# FIXED positioning (no overlap)
for i, delta in enumerate(summary["psnr_change"]):
    y_top = max(summary.loc[i, "psnr_before"], summary.loc[i, "psnr_after"]) + 0.7
    sign = "+" if delta >= 0 else ""
    plt.text(
        i, y_top,
        f"{sign}{delta:.2f} dB",
        ha="center",
        fontsize=11,
        fontweight="bold"
    )

plt.tight_layout()
plt.savefig(FIG_DIR / "figure_psnr_before_after_refined.png", dpi=400, bbox_inches="tight")
plt.close()

# ---------------------------------
# Figure (b): SSIM
# ---------------------------------
plt.figure(figsize=(9, 5.8))

bars1 = plt.bar(x - width/2, summary["ssim_before"], width, label="Before AI", alpha=0.9)
bars2 = plt.bar(x + width/2, summary["ssim_after"], width, label="After AI", alpha=0.9)

plt.xticks(x, summary["level"])
plt.xlabel("Degradation Level")
plt.ylabel("SSIM")
plt.title("(b) SSIM Comparison Before and After AI Enhancement")
plt.ylim(0.88, 1.00)
plt.grid(axis="y", linestyle="--", alpha=0.35)
plt.legend()

label_bars(bars1, fmt="{:.3f}")
label_bars(bars2, fmt="{:.3f}")

for i, delta in enumerate(summary["ssim_change"]):
    y_top = max(summary.loc[i, "ssim_before"], summary.loc[i, "ssim_after"]) + 0.006
    sign = "+" if delta >= 0 else ""
    plt.text(
        i, y_top,
        f"{sign}{delta:.3f}",
        ha="center",
        fontsize=11,
        fontweight="bold"
    )

plt.tight_layout()
plt.savefig(FIG_DIR / "figure_ssim_before_after_refined.png", dpi=400, bbox_inches="tight")
plt.close()

# ---------------------------------
# Figure (c): Usability
# ---------------------------------
plt.figure(figsize=(9.5, 6))

levels = usability_counts["level"].astype(str).tolist()
poor = usability_counts["poor_pct"].tolist()
partial = usability_counts["partial_pct"].tolist()
usable = usability_counts["usable_pct"].tolist()

bars_poor = plt.bar(levels, poor, color="#d62728", label="Poor")
bars_partial = plt.bar(levels, partial, bottom=poor, color="#ff7f0e", label="Partial")
bottom = [p + q for p, q in zip(poor, partial)]
bars_usable = plt.bar(levels, usable, bottom=bottom, color="#2ca02c", label="Usable")

plt.xlabel("Degradation Level")
plt.ylabel("Percentage (%)")
plt.title("(c) User-Perceived Image Usability After AI Enhancement")
plt.ylim(0, 100)
plt.grid(axis="y", linestyle="--", alpha=0.35)

plt.legend(handles=[bars_usable, bars_partial, bars_poor],
           labels=["Usable", "Partial", "Poor"])

for i in range(len(levels)):
    if poor[i] > 4:
        plt.text(i, poor[i]/2, f"{poor[i]:.1f}%", ha="center")
    if partial[i] > 4:
        plt.text(i, poor[i] + partial[i]/2, f"{partial[i]:.1f}%", ha="center")
    if usable[i] > 4:
        plt.text(i, poor[i] + partial[i] + usable[i]/2, f"{usable[i]:.1f}%", ha="center")

plt.tight_layout()
plt.savefig(FIG_DIR / "figure_usability_after_ai_refined.png", dpi=400, bbox_inches="tight")
plt.close()

print("Final refined graphs created.")
