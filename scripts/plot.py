import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Load results from simulation
df = pd.read_csv("../results/latency_results.csv")

baseline = df["baseline"]
optimized = df["optimized"]

# -------------------------
# 1. Line Plot (basic)
# -------------------------
plt.figure()
plt.plot(baseline, label="Baseline", alpha=0.7)
plt.plot(optimized, label="Optimized", alpha=0.7)

plt.xlabel("Request Index")
plt.ylabel("Latency (seconds)")
plt.title("Latency Comparison (Baseline vs Optimized)")
plt.legend()

plt.savefig("../results/line_plot.png")
plt.show()


# -------------------------
# 2. CDF Plot (VERY IMPORTANT)
# -------------------------

def cdf(data):
    sorted_data = np.sort(data)
    y = np.arange(len(data)) / float(len(data))
    return sorted_data, y

b_x, b_y = cdf(baseline)
o_x, o_y = cdf(optimized)

plt.figure()
plt.plot(b_x, b_y, label="Baseline")
plt.plot(o_x, o_y, label="Optimized")

plt.xlabel("Latency (seconds)")
plt.ylabel("CDF")
plt.title("CDF of Latency (Better = Left Shift)")
plt.legend()

plt.savefig("../results/cdf_plot.png")
plt.show()


# -------------------------
# 3. Print Summary Stats
# -------------------------
print("\n===== SUMMARY =====")
print("Baseline Avg:", baseline.mean())
print("Optimized Avg:", optimized.mean())

print("\nP95 Latency:")
print("Baseline P95:", baseline.quantile(0.95))
print("Optimized P95:", optimized.quantile(0.95))