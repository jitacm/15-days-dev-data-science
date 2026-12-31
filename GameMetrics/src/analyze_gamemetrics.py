from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from load_data import load_dataset

# Set up output paths
BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIGURES_DIR = BASE_DIR / "reports" / "figures"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# 1. Load raw dataset
df = load_dataset()
raw_rows = len(df)
print(f"Raw shape: {df.shape}")

# 2. Remove exact duplicate rows
duplicates_count = df.duplicated().sum()
df = df.drop_duplicates().copy()
clean_rows = len(df)
print(f"Exact duplicate rows removed: {duplicates_count}")
print(f"Rows after removing duplicates: {clean_rows}")

# 3. Clean publisher spacing and casing
raw_publishers = df["publisher"].nunique(dropna=True)
df["publisher"] = df["publisher"].astype("string").str.strip().str.title()
clean_publishers = df["publisher"].nunique(dropna=True)
print(f"Unique publishers: {raw_publishers} (raw) -> {clean_publishers} (cleaned)")

# 4. Handle release_year data type
missing_years = df["release_year"].isna().sum()
df["release_year"] = df["release_year"].astype("Int64")
print(f"Missing release_year values: {missing_years} (converted column to nullable Int64)")

# 5. Verify regional sales sum matches global_sales (within 4 decimal places)
sales_cols = ["north_america_sales", "europe_sales", "japan_sales", "other_sales"]
df["regional_sum"] = df[sales_cols].sum(axis=1).round(4)
mismatched_sales = (df["regional_sum"] != df["global_sales"].round(4)).sum()
print(f"Rows where regional sales sum != global_sales: {mismatched_sales}")

# 6. Check rows with missing scores despite having recorded review counts
missing_critic_with_reviews = (df["critic_score"].isna() & (df["critic_count"] > 0)).sum()
missing_user_with_reviews = (df["user_score"].isna() & (df["user_count"] > 0)).sum()
print(f"Missing critic_score with critic_count > 0: {missing_critic_with_reviews}")
print(f"Missing user_score with user_count > 0: {missing_user_with_reviews}")

# Save cleaned dataset
cleaned_csv_path = PROCESSED_DIR / "video_games_cleaned.csv"
df.drop(columns=["regional_sum"]).to_csv(cleaned_csv_path, index=False)
print(f"\nCleaned dataset saved to: {cleaned_csv_path}")

# Visual style
sns.set_theme(style="whitegrid")

# Chart 1: Regional Genre Share (Stacked Bar)
genre_region = df.groupby("genre")[sales_cols].sum()
genre_region_share = genre_region.div(genre_region.sum(axis=0), axis=1) * 100
genre_region_share.columns = ["North America", "Europe", "Japan", "Other"]

ax1 = genre_region_share.T.plot(
    kind="bar",
    stacked=True,
    figsize=(10, 6),
    colormap="tab10"
)
ax1.set_title("Genre Share of Total Sales by Region (%)")
ax1.set_ylabel("Share of Regional Sales (%)")
ax1.set_xlabel("Region")
ax1.legend(title="Genre", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.xticks(rotation=0)
plt.tight_layout()
fig1_path = FIGURES_DIR / "regional_genre_share.png"
plt.savefig(fig1_path, dpi=150)
plt.close()
print(f"Saved chart: {fig1_path}")

# Chart 2: Platform Releases Over Time
year_platform = (
    df.dropna(subset=["release_year"])
    .groupby(["release_year", "platform"])
    .size()
    .unstack(fill_value=0)
)
ax2 = year_platform.plot(kind="area", stacked=True, figsize=(11, 6), alpha=0.85)
ax2.set_title(f"Platform Releases Over Time (Excludes {missing_years} rows with missing year)")
ax2.set_ylabel("Number of Releases")
ax2.set_xlabel("Release Year")
ax2.legend(title="Platform", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
fig2_path = FIGURES_DIR / "platform_releases_over_time.png"
plt.savefig(fig2_path, dpi=150)
plt.close()
print(f"Saved chart: {fig2_path}")

# Chart 3: Critic Score vs User Score (Normalized to 0-100 scale)
score_df = df.dropna(subset=["critic_score", "user_score"]).copy()
excluded_scores = len(df) - len(score_df)
score_df["user_score_100"] = score_df["user_score"] * 10

plt.figure(figsize=(8, 6))
sns.scatterplot(
    data=score_df,
    x="critic_score",
    y="user_score_100",
    alpha=0.35,
    s=20,
    edgecolor=None
)
plt.plot([0, 100], [0, 100], color="red", linestyle="--", label="Perfect Agreement")
plt.title(f"Critic Score vs. User Score (n={len(score_df)}, excluded={excluded_scores})")
plt.xlabel("Critic Score (0-100)")
plt.ylabel("User Score (scaled 0-100)")
plt.legend()
plt.tight_layout()
fig3_path = FIGURES_DIR / "critic_vs_user_score.png"
plt.savefig(fig3_path, dpi=150)
plt.close()
print(f"Saved chart: {fig3_path}")

print("\nDone! All cleaning checks and charts completed successfully.")
