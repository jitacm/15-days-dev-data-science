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

# 2. Publisher sales concentration
pub_sales = (
    df.groupby("publisher")["global_sales"]
    .agg(total_sales="sum", game_count="count", avg_sales="mean")
    .sort_values("total_sales", ascending=False)
)
pub_sales["share_pct"] = (pub_sales["total_sales"] / pub_sales["total_sales"].sum()) * 100
print("\nPublisher Sales Summary:")
print(pub_sales.round(2))

# 3. Top 10 best-selling games
top_10_games = (
    df[["game_id", "game_name", "platform", "genre", "publisher", "global_sales"]]
    .sort_values("global_sales", ascending=False)
    .head(10)
)
print("\nTop 10 Best-Selling Games (million copies):")
print(top_10_games.to_string(index=False))

# 4. Studios with at least 20 releases for fair comparison
studio_stats = (
    df.groupby("developer")["global_sales"]
    .agg(game_count="count", total_sales="sum", avg_sales="mean")
    .query("game_count >= 20")
    .sort_values("avg_sales", ascending=False)
)
print(f"\nStudios with >= 20 releases: {len(studio_stats)}")
print(studio_stats.head(5).round(3))

# 5. Blockbuster sensitivity: Genre Mean vs Median global sales
genre_stats = (
    df.groupby("genre")["global_sales"]
    .agg(mean_sales="mean", median_sales="median", max_sales="max", count="count")
    .sort_values("mean_sales", ascending=False)
)
genre_stats["mean_to_median_ratio"] = genre_stats["mean_sales"] / genre_stats["median_sales"]
print("\nGenre Mean vs Median Global Sales (Blockbuster Sensitivity):")
print(genre_stats.round(4))

# Visual style
sns.set_theme(style="whitegrid")

# Chart 1: Publisher Market Share
plt.figure(figsize=(9, 5))
sns.barplot(x=pub_sales["share_pct"], y=pub_sales.index, palette="viridis", hue=pub_sales.index, legend=False)
plt.title("Publisher Share of Total Global Sales (%)")
plt.xlabel("Share of Global Sales (%)")
plt.ylabel("Publisher")
plt.tight_layout()
fig1 = FIGURES_DIR / "publisher_market_share.png"
plt.savefig(fig1, dpi=150)
plt.close()
print(f"\nSaved chart: {fig1}")

# Chart 2: Genre Mean vs Median Global Sales
plot_df = genre_stats[["mean_sales", "median_sales"]].reset_index().melt(
    id_vars="genre", var_name="metric", value_name="sales"
)
plt.figure(figsize=(10, 5))
sns.barplot(data=plot_df, x="genre", y="sales", hue="metric", palette="Set2")
plt.title("Genre Global Sales: Mean vs. Median (Checking Blockbuster Sensitivity)")
plt.xlabel("Genre")
plt.ylabel("Sales (million copies)")
plt.xticks(rotation=30, ha="right")
plt.legend(title="Metric")
plt.tight_layout()
fig2 = FIGURES_DIR / "genre_mean_vs_median.png"
plt.savefig(fig2, dpi=150)
plt.close()
print(f"Saved chart: {fig2}")

print("\nDone! Publisher and sales analysis completed.")
