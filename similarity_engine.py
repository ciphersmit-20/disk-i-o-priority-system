import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

df = pd.read_csv("data/features.csv")

# Feature matrix
# X = df.values
X = df.drop(columns=["time"]).values
# # Define critical profile
critical_profile = np.array([
    # 0.5,    #time(normalised mid value)
    0.01,   # delta
    0,      # read
    0.1,    # size
    0.5,    # lba
    0.1,    # seek
    0.8,    # queue_depth
    0.1,    # wait
    0       # pattern
])

# Compute similarity with profile
scores = cosine_similarity(X, [critical_profile]).flatten()
# sim_matrix = cosine_similarity(X)
# avg_sim = sim_matrix.mean(axis=1)

# Tune threshold
threshold = 0.7

df["priority"] = [
    "CRITICAL" if s > threshold else "NON_CRITICAL"
    for s in scores
]

df.to_csv("data/classified_io.csv", index=False)

print("✅ Improved classification done")
print(df["priority"].value_counts())