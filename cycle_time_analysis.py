"""
Mining Cycle Time Analysis
Script steps:
- Load dataset/mining_cycle_time.csv
- Clean data
- Feature engineering (CT, productivity, fuel per ton)
- Basic EDA and visualizations (saved to analysis/fig_*.png)
- Export summary table to analysis/summary_by_truck.csv

Run: python analysis/cycle_time_analysis.py
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set(style='whitegrid')

DATA_PATH = os.path.join('dataset', 'mining_cycle_time.csv')
OUT_DIR = 'analysis'
os.makedirs(OUT_DIR, exist_ok=True)

# Load
df = pd.read_csv(DATA_PATH, parse_dates=['date'])

# Data cleaning
# Drop completely empty rows
df = df.dropna(how='all')
# Ensure numeric columns non-negative, replace negatives with NaN then drop
num_cols = ['loading_time_min','hauling_time_min','dumping_time_min','return_time_min','distance_km','tonnage','fuel_liter']
for c in num_cols:
    df[c] = pd.to_numeric(df[c], errors='coerce')
    df.loc[df[c] < 0, c] = pd.NA

# Drop rows with essential missing values
df = df.dropna(subset=['loading_time_min','hauling_time_min','dumping_time_min','return_time_min','tonnage'])

# Feature engineering
df['cycle_time_min'] = df['loading_time_min'] + df['hauling_time_min'] + df['dumping_time_min'] + df['return_time_min']
# Productivity: tons per hour
df['tph'] = df['tonnage'] / (df['cycle_time_min'] / 60)
# Fuel per ton
df['fuel_per_ton'] = df['fuel_liter'] / df['tonnage']

# Remove extreme outliers in cycle_time (e.g., > 99th percentile)
ct_99 = df['cycle_time_min'].quantile(0.99)
if ct_99 and ct_99 > 0:
    df = df[df['cycle_time_min'] <= ct_99]

# Summary by truck
summary_truck = df.groupby('truck_id').agg(
    trips=('cycle_time_min','count'),
    avg_cycle_time_min=('cycle_time_min','mean'),
    median_cycle_time_min=('cycle_time_min','median'),
    avg_tph=('tph','mean'),
    avg_fuel_per_ton=('fuel_per_ton','mean')
).reset_index().sort_values('avg_cycle_time_min')

summary_truck.to_csv(os.path.join(OUT_DIR, 'summary_by_truck.csv'), index=False)

# Visualizations
plt.figure(figsize=(10,6))
sns.barplot(data=summary_truck, x='truck_id', y='avg_cycle_time_min', palette='viridis')
plt.title('Rata-rata Cycle Time per Truck (min)')
plt.ylabel('Avg Cycle Time (min)')
plt.xlabel('Truck ID')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'fig_avg_cycle_time_per_truck.png'))
plt.close()

# Distribution of cycle time
plt.figure(figsize=(8,5))
sns.histplot(df['cycle_time_min'], bins=15, kde=True, color='steelblue')
plt.title('Distribusi Cycle Time (min)')
plt.xlabel('Cycle Time (min)')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'fig_cycle_time_distribution.png'))
plt.close()

# Distance vs cycle time scatter
plt.figure(figsize=(8,6))
sns.scatterplot(data=df, x='distance_km', y='cycle_time_min', hue='rain_flag', palette=['green','blue'])
plt.title('Distance vs Cycle Time')
plt.xlabel('Distance (km)')
plt.ylabel('Cycle Time (min)')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'fig_distance_vs_cycle_time.png'))
plt.close()

# Cycle time by shift boxplot
plt.figure(figsize=(8,6))
sns.boxplot(data=df, x='shift', y='cycle_time_min', palette='Set2')
plt.title('Cycle Time per Shift')
plt.ylabel('Cycle Time (min)')
plt.xlabel('Shift')
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'fig_cycle_time_by_shift.png'))
plt.close()

# Save cleaned dataset sample and key KPIs
df.to_csv(os.path.join(OUT_DIR, 'cleaned_sample.csv'), index=False)

print('Analysis complete. Outputs saved to', OUT_DIR)
