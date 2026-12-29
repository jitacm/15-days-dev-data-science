from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set up paths
BASE_DIR = Path(__file__).resolve().parent.parent
CLEANED_CSV = BASE_DIR / "data" / "processed" / "video_games_cleaned.csv"
FIGURES_DIR = BASE_DIR / "reports" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# 1. Load cleaned dataset
df = pd.read_csv(CLEANED_CSV)
print(f"Loaded cleaned dataset: {df.shape}")

# 2. Critic vs User Score Disagreement (0-100 scale)
scored = df.dropna(subset=["critic_score", "user_score"]).copy()
scored["user_score_100"] = scored["user_score"] * 10
scored["score_gap"] = scored["critic_score"] - scored["user_score_100"]
scored["abs_gap"] = scored["score_gap"].abs()

print(f"\nMatched rows with both critic & user scores: {len(scored)}")
print(f"Mean signed gap (critic - user): {scored['score_gap'].mean():.2f}")
print(f"Mean absolute gap: {scored['abs_gap'].mean():.2f}")

print("\nTop 5 Largest Score Disagreements:")
top_gaps = scored.sort_values("abs_gap", ascending=False)[
    ["game_id", "game_name", "platform", "genre", "critic_score", "user_score_100", "score_gap"]
].head(5)
print(top_gaps.to_string(index=False))

print("\nAverage Absolute Disagreement by Genre:")
genre_gap = (
    scored.groupby("genre")["abs_gap"]
    .agg(mean_abs_gap="mean", count="count")
    .sort_values("mean_abs_gap", ascending=False)
)
print(genre_gap.round(2))

# 3. Review Volume vs User Score Spread
user_scored = df.dropna(subset=["user_score"]).copy()
user_scored["user_score_100"] = user_scored["user_score"] * 10
user_scored["review_bucket"] = pd.qcut(
    user_scored["user_count"], q=4, labels=["Low", "Medium-Low", "Medium-High", "High"]
)
bucket_stats = user_scored.groupby("review_bucket", observed=False)["user_score_100"].agg(
    count="count", mean="mean", std="std", min="min", max="max"
)
print("\nUser Score Spread by Review Count Quartile:")
print(bucket_stats.round(2))

# 4. Age Rating Distribution Across Genres
rating_df = df.dropna(subset=["age_rating"]).copy()
print(f"\nRows with recorded age_rating: {len(rating_df)} (missing: {df['age_rating'].isna().sum()})")
rating_ct = pd.crosstab(rating_df["genre"], rating_df["age_rating"], normalize="index") * 100
print("\nAge Rating Share (%) by Genre:")
print(rating_ct.round(1))

# Visual style
sns.set_theme(style="whitegrid")

# Chart 1: Average Critic-User Absolute Gap by Genre
plt.figure(figsize=(9, 5))
sns.barplot(
    x=genre_gap["mean_abs_gap"],
    y=genre_gap.index,
    palette="coolwarm",
    hue=genre_gap.index,
    legend=False,
)
plt.title("Average Critic vs. User Score Disagreement by Genre (0–100 Scale)")
plt.xlabel("Mean Absolute Score Gap")
plt.ylabel("Genre")
plt.tight_layout()
fig1 = FIGURES_DIR / "score_disagreement_by_genre.png"
plt.savefig(fig1, dpi=150)
plt.close()
print(f"\nSaved chart: {fig1}")

# Chart 2: Age Rating Distribution Across Genres (Stacked Bar)
ax = rating_ct.plot(kind="bar", stacked=True, figsize=(10, 5), colormap="Set2")
plt.title("Age Rating Distribution by Genre (%)")
plt.xlabel("Genre")
plt.ylabel("Share of Releases (%)")
plt.xticks(rotation=30, ha="right")
plt.legend(title="Age Rating", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
fig2 = FIGURES_DIR / "age_rating_by_genre.png"
plt.savefig(fig2, dpi=150)
plt.close()
print(f"Saved chart: {fig2}")

print("\nDone! Score disagreement and age rating analysis completed.")
