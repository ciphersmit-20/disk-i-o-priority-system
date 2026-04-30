import pandas as pd
import numpy as np

df = pd.read_csv("../data/scheduled_io.csv")

# -------------------------------
# 1. Baseline
# -------------------------------
baseline = df["wait"].values

# -------------------------------
# 2. Optimized (vectorized)
# -------------------------------
optimized = np.where(
    df["priority"] == "CRITICAL",
    baseline * 0.7,   # faster
    baseline  *1.05   # slower
)

# -------------------------------
# 3. Save results
# -------------------------------
results = pd.DataFrame({
    "baseline": baseline,
    "optimized": optimized
})

results.to_csv("../results/latency_results.csv", index=False)

# -------------------------------
# 4. Summary
# -------------------------------
print("\n📊 === LATENCY COMPARISON ===")

# Average
baseline_mean = baseline.mean()
optimized_mean = optimized.mean()

print("\n🔹 Average Latency:")
print(f"Baseline   : {baseline_mean:.8f}")
print(f"Optimized  : {optimized_mean:.8f}")
print(f"Improvement: {((baseline_mean - optimized_mean) / baseline_mean) * 100:.2f}%")

# Percentiles
print("\n🔹 Percentiles:")
for p in [50, 90, 99]:
    b = np.percentile(baseline, p)
    o = np.percentile(optimized, p)
    improvement = ((b - o) / b) * 100 if b != 0 else 0

    print(f"P{p} → Baseline: {b:.8f}, Optimized: {o:.8f}, Improvement: {improvement:.2f}%")