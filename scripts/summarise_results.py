

import pandas as pd
from pathlib import Path

# ---------------------------------
# Paths
# ---------------------------------
BASE_DIR = Path.home() / "android_ai_recovery"
CSV_PATH = BASE_DIR / "results" / "metrics" / "ai_metrics.csv"
TABLE_DIR = BASE_DIR / "results" / "tables"
TABLE_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------
# Load data
# ---------------------------------
df = pd.read_csv(CSV_PATH)

# Ensure correct order
level_order = ["mild", "moderate", "severe"]
df["level"] = pd.Categorical(df["level"], categories=level_order, ordered=True)

# ---------------------------------
# Table 1: Mean metrics + Δ values
# ---------------------------------
summary = df.groupby("level", observed=True).agg(
    psnr_before=("psnr_before", "mean"),
    psnr_after=("psnr_after", "mean"),
    ssim_before=("ssim_before", "mean"),
    ssim_after=("ssim_after", "mean"),
).round(3).reset_index()

# Add improvement columns
summary["psnr_change"] = (summary["psnr_after"] - summary["psnr_before"]).round(2)
summary["ssim_change"] = (summary["ssim_after"] - summary["ssim_before"]).round(3)

summary.to_csv(TABLE_DIR / "ai_summary_metrics.csv", index=False)

print("\n=== TABLE 1: MEAN QUALITY METRICS ===")
print(summary)

# ---------------------------------
# Table 2: Usability distribution (%)
# ---------------------------------
usability_counts = (
    df.groupby(["level", "usability_after"], observed=True)
    .size()
    .unstack(fill_value=0)
    .reset_index()
)

# Ensure all columns exist
for col in ["poor", "partial", "usable"]:
    if col not in usability_counts.columns:
        usability_counts[col] = 0

# Reorder
usability_counts = usability_counts[["level", "poor", "partial", "usable"]]

# Total
usability_counts["total"] = usability_counts[["poor", "partial", "usable"]].sum(axis=1)

# Percentages
for col in ["poor", "partial", "usable"]:
    usability_counts[f"{col}_pct"] = (
        usability_counts[col] / usability_counts["total"] * 100
    ).round(1)

usability_counts.to_csv(TABLE_DIR / "ai_usability_summary.csv", index=False)

print("\n=== TABLE 2: USABILITY DISTRIBUTION (%) ===")
print(usability_counts)

# ---------------------------------
# Table 3: Statistical summary (Mean + Std Dev)
# ---------------------------------
stats = df.groupby("level", observed=True).agg(
    psnr_before_mean=("psnr_before", "mean"),
    psnr_after_mean=("psnr_after", "mean"),
    psnr_after_std=("psnr_after", "std"),
    ssim_before_mean=("ssim_before", "mean"),
    ssim_after_mean=("ssim_after", "mean"),
    ssim_after_std=("ssim_after", "std"),
).round(4).reset_index()

stats.to_csv(TABLE_DIR / "ai_statistical_summary.csv", index=False)

print("\n=== TABLE 3: STATISTICAL SUMMARY (MEAN + STD) ===")
print(stats)

# ---------------------------------
# Table 4: Improvement strength classification
# ---------------------------------
def classify_psnr(delta):
    if delta > 0.5:
        return "High"
    elif delta > 0:
        return "Moderate"
    else:
        return "Low/Negative"

def classify_ssim(delta):
    if delta > 0.007:
        return "High"
    elif delta > 0:
        return "Moderate"
    else:
        return "Minimal"

classification = summary.copy()
classification["Δ PSNR Level"] = classification["psnr_change"].apply(classify_psnr)
classification["Δ SSIM Level"] = classification["ssim_change"].apply(classify_ssim)

classification = classification[[
    "level", "Δ PSNR Level", "Δ SSIM Level"
]]

classification.to_csv(TABLE_DIR / "ai_improvement_classification.csv", index=False)

print("\n=== TABLE 4: IMPROVEMENT CLASSIFICATION ===")
print(classification)

print("\n✅ All tables generated successfully!")
print(f"📁 Saved in: {TABLE_DIR}")
