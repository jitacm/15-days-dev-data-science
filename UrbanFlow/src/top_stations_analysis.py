import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/raw/citibike_trips.csv", low_memory=False)
print(f"Total rows: {len(df)}")

df = df.dropna(subset=['start_station_name'])
top10 = df['start_station_name'].value_counts().head(10).reset_index()
top10.columns = ['start_station_name', 'rides']
print(top10)
top10.to_csv("data/processed/top10_start_stations.csv", index=False)

plt.figure(figsize=(10,6))
plt.barh(top10['start_station_name'], top10['rides'])
plt.xlabel("Rides")
plt.title("Top 10 Busiest Start Stations")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig("reports/figures/top10_start_stations.png")
plt.close()
print("Done!")