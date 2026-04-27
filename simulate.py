import pandas as pd
import time

df = pd.read_csv("data/scheduled_io.csv")

start = time.time()

total_wait = 0
critical_wait = 0
critical_count = 0

for _, row in df.iterrows():
    if row["priority"] == "CRITICAL":
        delay = 0.00002   # faster
        critical_wait += delay
        critical_count += 1
    else:
        delay = 0.00008   # slower

    total_wait += delay
    time.sleep(delay)

end = time.time()

print("Total execution time:", end - start)
print("Average wait time:", total_wait / len(df))

if critical_count > 0:
    print("Critical avg wait:", critical_wait / critical_count)