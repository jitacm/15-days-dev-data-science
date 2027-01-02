import pandas as pd
import matplotlib.pyplot as plt
import os

df = pd.read_csv("data/raw/earthquakes.csv")
print("Shape:", df.shape)

# Magnitude bins
bins = [4.5, 5, 6, 7, 10]
labels = ["4.5-5", "5-6", "6-7", "7+"]
df["mag_bin"] = pd.cut(df["mag"], bins=bins, labels=labels, include_lowest=True)

print("\nMagnitude distribution:")
counts = df["mag_bin"].value_counts().sort_index()
print(counts)
print("\nMagnitude %:")
print((counts / counts.sum() * 100).round(2))

# Depth stats overall
print(f"\nDepth overall - Mean: {df['depth'].mean():.2f} km, Median: {df['depth'].median():.2f} km")

# Depth by magnitude bin
by_bin = df.groupby("mag_bin", observed=True)["depth"].agg(["count", "mean", "median"])
print("\nDepth by Magnitude bin:")
print(by_bin.round(2))

# Top 5 largest earthquakes
top5 = df.nlargest(5, "mag")[["mag", "place", "depth", "time"]]
print("\nTop 5 largest earthquakes:")
print(top5)

# Charts save karo - show nahi karna, warna atakega
os.makedirs("reports/figures", exist_ok=True)

plt.figure(figsize=(8, 5))
counts.plot(kind="bar")
plt.title("Earthquakes by Magnitude Bin (2023)")
plt.xlabel("Magnitude Bin")
plt.ylabel("Count")
plt.tight_layout()
plt.savefig("reports/figures/magnitude_distribution.png")
plt.close()

plt.figure(figsize=(8, 5))
by_bin["median"].plot(kind="bar")
plt.title("Median Depth by Magnitude Bin")
plt.xlabel("Magnitude Bin")
plt.ylabel("Median Depth (km)")
plt.tight_layout()
plt.savefig("reports/figures/depth_by_magnitude.png")
plt.close()

print("\nCharts saved!")
print("Done! Komal - Day 9 SeismoScope")