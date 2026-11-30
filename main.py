import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# load the weather data
df = pd.read_csv("weather.csv")
print("Dataset size:", df.shape)

# clean missing values and repeated date-region records
print("\nMissing values:\n", df.isna().sum())
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date", "region"])

for col in ["temperature_c", "precipitation_mm", "wind_speed_kmh"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
    df[col] = df[col].fillna(df[col].median())

df = df.drop_duplicates(subset=["date", "region"])
df = df.sort_values(["region", "date"])
print("\nDataset size after cleaning:", df.shape)

# check possible outliers using the iqr method; keep them because they may be real weather events
print("\nPossible outliers:")
for col in ["temperature_c", "precipitation_mm", "wind_speed_kmh"]:
    q1, q3 = np.percentile(df[col], [25, 75])
    iqr = q3 - q1
    outliers = df[(df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)]
    print(col, ":", len(outliers))

# task 1: calculate the average temperature for each month across all regions
monthly = df.groupby(df["date"].dt.month)["temperature_c"].mean().reindex(range(1, 13))
months = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
monthly.index = months
print("\nTask 1. Average temperature by month:\n", monthly.round(1))

plt.figure(figsize=(10, 5))
plt.bar(monthly.index, monthly.values, color="orange")
plt.title("Average Temperature by Month")
plt.xlabel("Month")
plt.ylabel("Temperature (°C)")
plt.savefig("task1_month_temp.png", dpi=150, bbox_inches="tight")
plt.close()

# task 2: find the region with the highest total precipitation
rain = df.groupby("region")["precipitation_mm"].sum().sort_values(ascending=False)
print("\nTask 2. Total precipitation by region:\n", rain.round(1))
print("Most precipitation:", rain.index[0], "-", round(rain.iloc[0], 1), "mm")

plt.figure(figsize=(8, 5))
plt.bar(rain.index, rain.values, color="steelblue")
plt.title("Total Precipitation by Region")
plt.xlabel("Region")
plt.ylabel("Precipitation (mm)")
plt.savefig("task2_precipitation.png", dpi=150, bbox_inches="tight")
plt.close()

# task 3: show daily temperature and the seven-day average for one selected region
selected_region = "Almaty"
region = df[df["region"] == selected_region].sort_values("date")
trend = region["temperature_c"].rolling(7).mean()
print("\nTask 3.", selected_region)
print("Hottest:", region["temperature_c"].max(), "°C")
print("Coldest:", region["temperature_c"].min(), "°C")

plt.figure(figsize=(12, 5))
plt.plot(region["date"], region["temperature_c"], label="Daily temperature", color="lightcoral")
plt.plot(region["date"], trend, label="7-day average", color="darkred")
plt.title("Temperature Trend in " + selected_region)
plt.xlabel("Date")
plt.ylabel("Temperature (°C)")
plt.legend()
plt.savefig("task3_trend.png", dpi=150, bbox_inches="tight")
plt.close()

# task 4: calculate correlations between all three weather measurements
cols = ["temperature_c", "wind_speed_kmh", "precipitation_mm"]
corr = df[cols].corr().round(2)
print("\nTask 4. Correlation matrix:\n", corr)

# scatter plots show each pair of variables
fig, ax = plt.subplots(1, 3, figsize=(15, 4))
pairs = [(cols[0], cols[1]), (cols[0], cols[2]), (cols[1], cols[2])]
for i, (x, y) in enumerate(pairs):
    ax[i].scatter(df[x], df[y], s=8)
    ax[i].set_xlabel(x)
    ax[i].set_ylabel(y)
    ax[i].set_title(x + " vs " + y)
plt.tight_layout()
plt.savefig("task4_correlation.png", dpi=150, bbox_inches="tight")
plt.close()

# task 5: find the most stable temperature day in each region
df["change"] = df.groupby("region")["temperature_c"].diff().abs()

print("\nTask 5. Most stable days in each region:")

for name in df["region"].unique():
    part = df[df["region"] == name]
    smallest = part["change"].min()
    best = part[part["change"] == smallest]

    print(name)
    print(best[["date", "temperature_c", "change"]].round(1).to_string(index=False))

min_change = df.groupby("region")["change"].min()

plt.figure(figsize=(8, 5))
bars = plt.bar(min_change.index, min_change.values, color="mediumpurple")
plt.title("Smallest Day-to-Day Temperature Change")
plt.xlabel("Region")
plt.ylabel("Temperature change (°C)")

# show the value above each bar, including zero values
for bar, value in zip(bars, min_change.values):
    plt.text(bar.get_x() + bar.get_width() / 2, value + 0.002,
             f"{value:.1f}", ha="center")

plt.ylim(0, max(min_change.values) + 0.03)
plt.savefig("task5_stability.png", dpi=150, bbox_inches="tight")
plt.close()

print("\nDone! 5 charts were saved as PNG files.")
