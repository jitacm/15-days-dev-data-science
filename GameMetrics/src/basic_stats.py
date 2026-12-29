"""
GameMetrics - Basic Data Overview Script
JIT ACM 15 Days Dev Challenge 2026 (Day 5 - Data Science Track)
"""

from pathlib import Path
import pandas as pd


# Locate the dataset inside data/raw or data/processed
project_root = Path(__file__).resolve().parent.parent
data_dir = project_root / "data"

csv_files = list((data_dir / "raw").glob("*.csv")) + list((data_dir / "processed").glob("*.csv"))
if not csv_files:
    raise FileNotFoundError(f"No CSV file found in {data_dir}")

file_path = csv_files[0]
print(f"Loaded file: {file_path.name}")

# Read dataset into a table (DataFrame)
df = pd.read_csv(file_path)

# 1. Check total rows and columns
print(f"\nShape (rows, columns): {df.shape}")

# 2. Check duplicate rows
print(f"Duplicate rows: {df.duplicated().sum()}")

# 3. Check missing (empty) values in each column
print("\nMissing values per column:")
print(df.isnull().sum())

# 4. Show basic summary for numeric columns (count, mean, min, max)
print("\nSummary statistics (numeric columns):")
print(df.describe())
