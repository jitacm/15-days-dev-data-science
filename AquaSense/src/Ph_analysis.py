import pandas as pd
import matplotlib.pyplot as plt

# Load the water quality dataset
df = pd.read_csv("../data/raw/water_quality.csv")

# Select pH values and remove missing data
ph_data = df["ph"].dropna()

# Display basic statistics
print("Total pH readings:", len(ph_data))
print("Mean pH:", ph_data.mean())
print("Median pH:", ph_data.median())
print("Minimum pH:", ph_data.min())
print("Maximum pH:", ph_data.max())

# Plot pH distribution
plt.figure(figsize=(8, 5))
plt.hist(ph_data, bins=30, edgecolor="black")

plt.title("Distribution of pH in Water Quality Samples")
plt.xlabel("pH")
plt.ylabel("Frequency")

plt.tight_layout()
plt.show()
