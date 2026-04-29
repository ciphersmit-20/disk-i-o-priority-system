import pandas as pd

df = pd.read_csv("../data/classified_io.csv")

# Map priority
df["priority_val"] = df["priority"].map({
    "CRITICAL": 0,
    "NON_CRITICAL": 1
})

# Sort: critical first, then by time
df_sorted = df.sort_values(by=["priority_val", "time"])

df_sorted.to_csv("../data/scheduled_io.csv", index=False)

print("✅ Scheduling complete")
print(df_sorted.head())