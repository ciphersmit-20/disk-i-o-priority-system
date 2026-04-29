import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

# Load data
df = pd.read_csv("data/features.csv")

print("\n===== E1-A: Distribution =====")
print(df[["delta","size","seek","queue_depth","wait","pattern"]].describe())


print("\n===== E1-B: Correlation with wait =====")
corr = df[["delta","size","seek","queue_depth","pattern","wait"]].corr()
print(corr["wait"].sort_values(ascending=False))


print("\n===== E1-C: Binned Analysis =====")
def binned_mean(feature, bins=5):
    df["_bin"] = pd.qcut(df[feature], q=bins, duplicates="drop")
    return df.groupby("_bin")["wait"].mean()

for f in ["queue_depth","seek","size","delta"]:
    print(f"\n{f} vs wait:")
    print(binned_mean(f))


print("\n===== E1-D: Feature Ablation =====")
features = ["delta","type","size","lba","seek","queue_depth","wait","pattern"]

for drop in features:
    X = df[features].drop(columns=[drop])

    profile = df.nsmallest(int(0.2 * len(df)), "wait")[X.columns].mean().values.reshape(1, -1)

    sim = cosine_similarity(X, profile).flatten()
    priority = np.where(sim > 0.7, "CRITICAL", "NON_CRITICAL")

    lat = np.where(priority == "CRITICAL", 0.00002, 0.00008)

    print(f"Removed {drop} → Avg latency: {np.mean(lat)}")


print("\n===== E1-E: Group Comparison =====")

low_seek = df[df["seek"] < df["seek"].quantile(0.25)]["wait"].mean()
high_seek = df[df["seek"] > df["seek"].quantile(0.75)]["wait"].mean()

print("Low seek avg wait:", low_seek)
print("High seek avg wait:", high_seek)

with open("experiments/feature_results.txt", "w") as f:
    f.write(str(corr))