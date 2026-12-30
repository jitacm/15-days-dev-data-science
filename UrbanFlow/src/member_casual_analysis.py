import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/raw/citibike_trips.csv", low_memory=False)
print(f"Total rows: {len(df)}")

df['started_at'] = pd.to_datetime(df['started_at'], errors='coerce')
df['ended_at'] = pd.to_datetime(df['ended_at'], errors='coerce')
df = df.dropna(subset=['started_at', 'ended_at'])

# Duration in minutes
df['duration_min'] = (df['ended_at'] - df['started_at']).dt.total_seconds() / 60

# Keep valid: 0 to 180 min, remove negative
df = df[(df['duration_min'] >= 0) & (df['duration_min'] <= 180)]
print(f"Valid rows: {len(df)}")

# 1. Avg duration by member_casual
summary = df.groupby('member_casual')['duration_min'].agg(['count', 'mean', 'median']).reset_index()
print(summary)
summary.to_csv("data/processed/member_casual_duration.csv", index=False)

# 2. Rideable type by member_casual
cross = pd.crosstab(df['member_casual'], df['rideable_type'])
print(cross)
cross.to_csv("data/processed/member_rideable_type.csv")

# Charts
plt.figure(figsize=(8,5))
df.boxplot(column='duration_min', by='member_casual')
plt.title("Ride Duration by Member vs Casual")
plt.suptitle("")
plt.ylabel("Duration (minutes)")
plt.tight_layout()
plt.savefig("reports/figures/duration_by_membership.png")
plt.close()

plt.figure(figsize=(8,5))
cross.plot(kind='bar', stacked=True)
plt.title("Rideable Type by Membership")
plt.ylabel("Rides")
plt.tight_layout()
plt.savefig("reports/figures/rideable_by_membership.png")
plt.close()

print("Done!")