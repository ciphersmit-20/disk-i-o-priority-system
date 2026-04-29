import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load scheduled data
df = pd.read_csv("../data/scheduled_io.csv")

latencies = []

# Simulate latency (same logic as simulate.py)
for _, row in df.iterrows():
    if row["priority"] == "CRITICAL":
        delay = 0.00002
    else:
        delay = 0.00008

    latencies.append(delay)

latencies = np.array(latencies)

# Sort latencies
lat_sorted = np.sort(latencies)

# Percentiles
percentiles = np.linspace(0, 100, len(lat_sorted))

# Plot optimized
plt.plot(percentiles, lat_sorted, label="Optimized")

# Baseline (all slow)
baseline = np.full_like(lat_sorted, 0.00008)
plt.plot(percentiles, baseline, label="Baseline")

plt.xlabel("Percentile")
plt.ylabel("Latency")
plt.title("Latency vs Percentile (CDF)")
plt.legend()

plt.savefig("results/cdf_plot.png")
plt.show()