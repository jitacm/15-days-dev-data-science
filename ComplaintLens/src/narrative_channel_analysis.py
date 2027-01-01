import pandas as pd
import matplotlib.pyplot as plt
import os

df = pd.read_csv("data/raw/consumer_complaints.csv")
print("Shape:", df.shape)

# 1. Narrative availability - text print NAHI karna, sirf count
narrative_col = "Consumer complaint narrative"
df["has_narrative"] = df[narrative_col].notna() & (df[narrative_col].astype(str).str.strip() != "") & (df[narrative_col].astype(str).str.strip() != "nan")

overall_pct = df["has_narrative"].mean() * 100
print(f"\nNarrative available: {df['has_narrative'].sum()} / {len(df)} = {overall_pct:.2f}%")
print(f"Narrative blank: {(~df['has_narrative']).sum()} = {100-overall_pct:.2f}%")

# 2. Narrative % by Product
by_product = df.groupby("Product")["has_narrative"].agg(["sum", "count", "mean"])
by_product["narrative_pct"] = by_product["mean"] * 100
by_product = by_product.sort_values("narrative_pct", ascending=False)
print("\nNarrative % by Product:")
print(by_product[["sum", "count", "narrative_pct"]].round(2))

# 3. Submitted via counts
print("\nSubmitted via counts:")
submitted = df["Submitted via"].value_counts(dropna=False)
print(submitted)
print("\nSubmitted via %:")
print((submitted / len(df) * 100).round(2))

# 4. Complaints by month - Jan vs Feb 2026
df["Date received"] = pd.to_datetime(df["Date received"], errors="coerce")
df["month"] = df["Date received"].dt.to_period("M")
print("\nComplaints by month:")
print(df["month"].value_counts().sort_index())

# 5. Charts save karo
os.makedirs("reports/figures", exist_ok=True)

plt.figure(figsize=(10, 5))
submitted.plot(kind="bar")
plt.title("Complaints by Submitted via")
plt.xlabel("Submitted via")
plt.ylabel("Count")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig("reports/figures/submitted_via_counts.png")
plt.close()

plt.figure(figsize=(12, 6))
by_product["narrative_pct"].plot(kind="bar")
plt.title("Narrative Availability % by Product")
plt.xlabel("Product")
plt.ylabel("Narrative %")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig("reports/figures/narrative_by_product.png")
plt.close()

print("\nCharts saved: reports/figures/submitted_via_counts.png")
print("Charts saved: reports/figures/narrative_by_product.png")
print("Done! Komal - Issue #128")