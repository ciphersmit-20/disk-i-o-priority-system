import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

# ================================
# Load data
# ================================
df = pd.read_csv("data/features.csv")

# Feature list
features = ["time","delta","type","size","lba","seek","queue_depth","wait","pattern"]

# ================================
# Helper function: compute latency
# ================================
def compute_latency(priority):
    return np.where(priority == "CRITICAL", 0.00002, 0.00008)


# ================================
# STEP 1: BASELINE (no feature removed)
# ================================
X_full = df[features]

profile_full = df.nsmallest(int(0.2 * len(df)), "wait")[features].mean().values.reshape(1, -1)

sim_full = cosine_similarity(X_full, profile_full).flatten()

priority_full = np.where(sim_full > 0.7, "CRITICAL", "NON_CRITICAL")

lat_full = compute_latency(priority_full)
baseline_latency = np.mean(lat_full)



print("\n===== BASELINE =====")
print(f"Baseline Avg Latency     : {baseline_latency:.10f}")
# print(f"CRITICAL Requests        : {critical_count}")
# print(f"NON_CRITICAL Requests    : {non_critical_count}")

# ================================
# STEP 2: FEATURE ABLATION
# ================================
results = []

for drop in features:

    print(f"\nRemoving feature: {drop}")

    # Remove one feature
    X = df[features].drop(columns=[drop])

    # Build profile using same logic
    profile = df.nsmallest(int(0.2 * len(df)), "wait")[X.columns].mean().values.reshape(1, -1)

    # Similarity
    sim = cosine_similarity(X, profile).flatten()

    # Classification
    priority = np.where(sim > 0.7, "CRITICAL", "NON_CRITICAL")

    # Latency
    lat = compute_latency(priority)
    avg_lat = np.mean(lat)

    # Change from baseline
    change = avg_lat - baseline_latency

    results.append({
        "feature_removed": drop,
        "avg_latency": avg_lat,
        "change_from_baseline": change
    })


# ================================
# STEP 3: RESULTS TABLE
# ================================
results_df = pd.DataFrame(results)

# Sort by impact (absolute change)
results_df["abs_change"] = results_df["change_from_baseline"].abs()
results_df = results_df.sort_values(by="abs_change", ascending=False)

print("\n===== FEATURE IMPORTANCE (SORTED) =====")
print(results_df[["feature_removed","avg_latency","change_from_baseline"]])



# Add baseline row
baseline_row = pd.DataFrame([{
    "feature_removed": "NONE (BASELINE)",
    "avg_latency": baseline_latency,
    "change_from_baseline": 0
}])

results_df = pd.concat([baseline_row, results_df], ignore_index=True)
# ================================
# STEP 4: SAVE RESULTS (optional)
# ================================
results_df.to_csv("experiments/feature_importance.csv", index=False)

print("\n✅ Results saved to experiments/feature_importance.csv")