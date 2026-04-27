import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

df = pd.read_csv("data/scheduled_io.csv")

ratios = [2, 3, 4, 5]

plt.figure()

for ratio in ratios:

    latencies = []

    for _, row in df.iterrows():
        base = 0.00002

        if row["priority"] == "CRITICAL":
            latency = base
        else:
            latency = base * ratio

        latencies.append(latency)

    latencies = np.array(latencies)
    lat_sorted = np.sort(latencies)
    percentiles = np.linspace(0, 100, len(lat_sorted))

    plt.plot(percentiles, lat_sorted, label=f"Ratio {ratio}")

plt.xlabel("Percentile")
plt.ylabel("Latency")
plt.title("CDF for Different Latency Ratios")
plt.legend()

plt.savefig("results/ratio_cdf.png")
plt.show()