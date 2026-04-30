import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler

# -------------------------------
# 1. Load features
# -------------------------------
df = pd.read_csv("../data/features_hm0.csv")

# -------------------------------
# 2. Select feature columns
# -------------------------------
feature_cols = [
    "delta",
    "type",
    "size",
    "lba",
    "seek",
    "queue_depth",
    "wait",
    "pattern"
]

X = df[feature_cols].values

# -------------------------------
# 3. Normalize features (CRITICAL FIX)
# -------------------------------
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

# -------------------------------
# 4. Define critical profile (same scale: 0–1)
# -------------------------------
critical_profile = np.array([
    0.0,   # delta → low gap = critical
    0.0,   # read
    0.1,   # small size
    0.5,   # neutral LBA
    0.1,   # low seek
    1.0,   # high queue depth
    0.2,   # moderate wait
    0.0    # sequential
])

# -------------------------------
# 5. Compute cosine similarity
# -------------------------------
scores = cosine_similarity(X_scaled, [critical_profile]).flatten()

df["similarity"] = scores

# -------------------------------
# 6. Debug similarity distribution
# -------------------------------
print("\n🔍 Similarity Stats:")
print(pd.Series(scores).describe())

# -------------------------------
# 7. Choose threshold (DATA-DRIVEN)
# -------------------------------
threshold = np.percentile(scores, 80)  # top 20% as critical

print(f"\n🎯 Threshold chosen: {threshold:.4f}")

# -------------------------------
# 8. Classification
# -------------------------------
df["priority"] = np.where(
    df["similarity"] > threshold,
    "CRITICAL",
    "NON_CRITICAL"
)

# -------------------------------
# 9. Save output
# -------------------------------
df.to_csv("../data/classified_io.csv", index=False)

# -------------------------------
# 10. Result summary
# -------------------------------
print("\n✅ Improved classification done")
print(df["priority"].value_counts())