import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# 1. Load data
df = pd.read_csv("data/raw/citibike_trips.csv", low_memory=False)
print(f"Total rows: {len(df)}")

# 2. Parse started_at
df['started_at'] = pd.to_datetime(df['started_at'], errors='coerce')
df = df.dropna(subset=['started_at'])

# 3. Extract hour and weekday
df['hour'] = df['started_at'].dt.hour
df['weekday'] = df['started_at'].dt.day_name()

# 4. Rides by hour
by_hour = df.groupby('hour').size().reset_index(name='rides')
print(by_hour)
by_hour.to_csv("data/processed/rides_by_hour.csv", index=False)

# 5. Rides by weekday
order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
by_weekday = df.groupby('weekday').size().reindex(order).reset_index(name='rides')
print(by_weekday)
by_weekday.to_csv("data/processed/rides_by_weekday.csv", index=False)

# 6. Charts
plt.figure(figsize=(10,5))
plt.bar(by_hour['hour'], by_hour['rides'])
plt.xlabel("Hour of Day")
plt.ylabel("Number of Rides")
plt.title("Citi Bike Rides by Hour")
plt.tight_layout()
plt.savefig("reports/figures/rides_by_hour.png")
plt.close()

plt.figure(figsize=(10,5))
plt.bar(by_weekday['weekday'], by_weekday['rides'])
plt.xlabel("Weekday")
plt.ylabel("Number of Rides")
plt.title("Citi Bike Rides by Weekday")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig("reports/figures/rides_by_weekday.png")
plt.close()

print("Done! Peak hour:", by_hour.loc[by_hour['rides'].idxmax(), 'hour'])