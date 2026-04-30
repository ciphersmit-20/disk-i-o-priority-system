import pandas as pd
import numpy as np

# -------------------------------
# 1. Load MSR Dataset
# -------------------------------
# NOTE: header=None because your file had no proper headers
df = pd.read_csv("../data/hm_0.csv", header=None)

# Assign correct column names
df.columns = [
    "timestamp", "host", "disk",
    "type", "offset", "size", "response_time"
]

# Convert numeric columns
df["timestamp"] = pd.to_numeric(df["timestamp"])
df["offset"] = pd.to_numeric(df["offset"])
df["size"] = pd.to_numeric(df["size"])
df["response_time"] = pd.to_numeric(df["response_time"])

print(" Raw data loaded")
print(df.head())


# -------------------------------
# 2. Unit Conversion
# -------------------------------
# timestamp: ns → seconds
df["time"] = (df["timestamp"] - df["timestamp"].min()) / 1e7

# response_time: microseconds → seconds
df["wait"] = df["response_time"] / 1e6

# offset → lba (we can normalize later)
df["lba"] = df["offset"]

# size normalization (0 to 1)
df["size"] = df["size"] / df["size"].max()


# -------------------------------
# 3. Encode type (Read/Write)
# -------------------------------
df["type"] = df["type"].map({"Read": 0, "Write": 1})

# In case dataset has lowercase or other formats
df["type"] = df["type"].fillna(0)


# -------------------------------
# 4. Sort by time (VERY IMPORTANT)
# -------------------------------
df = df.sort_values(by="time").reset_index(drop=True)


# -------------------------------
# 5. Derived Features
# -------------------------------

# 5.1 Delta (inter-arrival time)
df["delta"] = df["time"].diff().fillna(0)


# 5.2 Seek (disk movement)
df["seek"] = df["lba"].diff().abs().fillna(0)

# Normalize seek (optional but recommended)
if df["seek"].max() != 0:
    df["seek"] = df["seek"] / df["seek"].max()


# 5.3 Pattern (sequential vs random)
# Using dynamic threshold (75th percentile)
seek_threshold = df["seek"].quantile(0.75)
df["pattern"] = (df["seek"] > seek_threshold).astype(int)


# 5.4 Queue Depth (approximation using sliding window)
window = 0.001
queue_depth = []

times = df["time"].values
start = 0

for i in range(len(times)):
    while times[i] - times[start] > window:
        start += 1
    queue_depth.append(i - start + 1)

df["queue_depth"] = queue_depth


# -------------------------------
# 6. Final Feature Selection
# -------------------------------
features = df[[
    "time",
    "delta",
    "type",
    "size",
    "lba",
    "seek",
    "queue_depth",
    "wait",
    "pattern"
]]
print("Reached before saving features")
# Save features
features.to_csv("../data/features_hm0.csv", index=False)

print("\n Feature extraction complete")
print(features.head())


# -------------------------------
# 7. Basic sanity checks
# -------------------------------
print("\n Feature summary:")
print(features.describe())