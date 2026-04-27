import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

df = pd.read_csv("data/scheduled_io.csv")

latencies = []

for _, row in df.iterrows():

    # Base latency
    base = 0.00001

    # Queue effect
    queue_effect = row["queue_depth"] * 0.000002

    # Seek effect (already normalized)
    seek_effect = row["seek"] * 0.00001

    # Size effect
    size_effect = row["size"] * 0.000003

    latency = base + queue_effect + seek_effect + size_effect

    # Priority scaling
    if row["priority"] == "CRITICAL":
        latency *= 0.7
    else:
        latency *= 1.2

    latencies.append(latency)

latencies = np.array(latencies)

# Sort for CDF
lat_sorted = np.sort(latencies)
percentiles = np.linspace(0, 100, len(lat_sorted))

plt.plot(percentiles, lat_sorted, label="Feature-Based Model")

plt.xlabel("Percentile")
plt.ylabel("Latency")
plt.title("Latency vs Percentile (Feature-Based Model)")
plt.legend()

plt.savefig("results/feature_cdf.png")
plt.show()