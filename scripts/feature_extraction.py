import pandas as pd

data = []
prev_time = None
prev_lba = None

with open("../data/io_data.txt", "r", errors="ignore") as f:
    for line in f:
        parts = line.split()

        try:
            # Only take QUEUE events (actual I/O requests)
            if len(parts) < 10 or parts[5] != "Q":
                continue

            # Timestamp
            time = float(parts[3])

            # Read/Write info
            rw_info = parts[6]

            if "R" in rw_info:
                rw = 0
            elif "W" in rw_info:
                rw = 1
            else:
                continue

            # LBA
            lba = int(parts[7])

            # Size (blocks → approximate)
            size = int(parts[9]) if len(parts) > 9 else 0

            # Inter-arrival time
            delta = 0 if prev_time is None else time - prev_time

            # Seek distance
            seek = 0 if prev_lba is None else abs(lba - prev_lba)

            # Access pattern (simple heuristic)
            pattern = 0 if seek < 100 else 1

            # Simulated queue depth
            queue_depth = len(data) % 10

            # Simulated wait time
            wait = delta * 1000

            data.append([
                time, delta, rw, size, lba,
                seek, queue_depth, wait, pattern
            ])

            prev_time = time
            prev_lba = lba

        except:
            continue

# Create dataframe
df = pd.DataFrame(data, columns=[
    "time", "delta", "type", "size", "lba",
    "seek", "queue_depth", "wait", "pattern"
])

# Normalize features
if len(df) > 0:
    if df["time"].max() != 0:
        df["time"] = df["time"] / df["time"].max()
    # Size
    if df["size"].max() != 0:
        df["size"] = df["size"] / df["size"].max()

    # LBA
    if df["lba"].max() != 0:
        df["lba"] = df["lba"] / df["lba"].max()

    # Seek
    if df["seek"].max() != 0:
        df["seek"] = df["seek"] / df["seek"].max()

    # Delta (time gap)
    if df["delta"].max() != 0:
        df["delta"] = df["delta"] / df["delta"].max()

    # Wait time
    if df["wait"].max() != 0:
        df["wait"] = df["wait"] / df["wait"].max()

df.to_csv("../data/features.csv", index=False)

print("✅ Feature extraction complete")
print(df.head())