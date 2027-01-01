"""
ComplaintLens - Day 8 - Issue #126
Dispatch delay analysis by Product and Submitted via
Author: Komal Ghormare
Dataset: data/raw/consumer_complaints.csv - 25,960 rows, 16 columns
"""

import pandas as pd
import matplotlib.pyplot as plt
import os

# 1. Load data
df = pd.read_csv("data/raw/consumer_complaints.csv", low_memory=False, dtype=str)
print("Shape:", df.shape)

# 2. Parse dates
df["Date received"] = pd.to_datetime(df["Date received"], errors="coerce")
df["Date sent to company"] = pd.to_datetime(df["Date sent to company"], errors="coerce")

# 3. Dispatch delay
df["dispatch_delay_days"] = (df["Date sent to company"] - df["Date received"]).dt.days

print(df["dispatch_delay_days"].describe())
print("Missing delay:", int(df["dispatch_delay_days"].isna().sum()))
print("Negative delay:", int((df["dispatch_delay_days"] < 0).sum()))
print("Same-day (0 days):", int((df["dispatch_delay_days"] == 0).sum()))

# 4. Product wise - sirf 100+ wale
product_delay = df.groupby("Product")["dispatch_delay_days"].agg(["count", "median", "mean"]).sort_values("median", ascending=False)
product_delay = product_delay[product_delay["count"] >= 100]
print(product_delay)

# 5. Channel wise
channel_delay = df.groupby("Submitted via")["dispatch_delay_days"].agg(["count", "median", "mean"]).sort_values("median", ascending=False)
print(channel_delay)

# 6. Charts + CSV save
os.makedirs("reports/figures", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

product_delay["median"].plot(kind="bar", color="#1D4ED8")
plt.title("Median Dispatch Delay by Product (days) - ComplaintLens")
plt.ylabel("Median Days")
plt.tight_layout()
plt.savefig("reports/figures/dispatch_delay_by_product.png")
plt.show()

channel_delay["median"].plot(kind="bar", color="#D4A017")
plt.title("Median Dispatch Delay by Submitted Via (days) - ComplaintLens")
plt.ylabel("Median Days")
plt.tight_layout()
plt.savefig("reports/figures/dispatch_delay_by_channel.png")
plt.show()

product_delay.to_csv("data/processed/dispatch_delay_by_product.csv")
channel_delay.to_csv("data/processed/dispatch_delay_by_channel.csv")

print("Done! Komal - Day 8 - Issue #126")