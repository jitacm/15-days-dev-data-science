import pandas as pd
import matplotlib.pyplot as plt
import os

df = pd.read_csv("data/raw/earthquakes.csv")
print("Shape:", df.shape)

# Depth bins
bins = [0, 10, 30, 70, 150, 1000]
labels = ["0-10", "10-30", "30-70", "70-150", "150+"]
df["depth_bin"] = pd.cut(df["depth"], bins=bins, labels=labels, include_lowest=True)

print("\nDepth distribution:")
counts = df["depth_bin"].value_counts().sort_index()
print(counts)
print("\nDepth %:")
print((counts / counts.sum() * 100).round(2))

print(f"\nDepth overall - Mean: {df['depth'].mean():.2f} km, Median: {df['depth'].median():.2f} km")

# Top 5 networks
print("\nTop 5 networks (net):")
top_nets = df["net"].value_counts().head(5)
print(top_nets)
print("\nTop networks %:")
print((top_nets / len(df) * 100).round(2))

# Top networks - mean mag and median depth
top_net_list = top_nets.index.tolist()
by_net = df[df["net"].isin(top_net_list)].groupby("net").agg(
    count=("mag", "count"),
    mean_mag=("mag", "mean"),
    median_depth=("depth", "median")
).sort_values("count", ascending=False)
print("\nTop networks stats:")
print(by_net.round(2))

# Charts
os.makedirs("reports/figures", exist_ok=True)

plt.figure(figsize=(8, 5))
counts.plot(kind="bar")
plt.title("Earthquakes by Depth Bin (2023)")
plt.xlabel("Depth Bin (km)")
plt.ylabel("Count")
plt.tight_layout()
plt.savefig("reports/figures/depth_distribution.png")
plt.close()

plt.figure(figsize=(8, 5))
top_nets.plot(kind="bar")
plt.title("Top 5 Reporting Networks")
plt.xlabel("Network (net)")
plt.ylabel("Count")
plt.tight_layout()
plt.savefig("reports/figures/top_networks.png")
plt.close()

print("\nCharts saved!")
print("Done! Komal - Day 9 SeismoScope Issue 3")