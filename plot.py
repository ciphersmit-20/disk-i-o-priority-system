import matplotlib.pyplot as plt

# Dummy comparison (you can improve later)
baseline = [6, 7, 8, 9, 10]
optimized = [4, 5, 6, 6, 7]

plt.plot(baseline, label="Baseline")
plt.plot(optimized, label="Optimized")

plt.xlabel("Time")
plt.ylabel("Latency")
plt.title("Performance Comparison")

plt.legend()

plt.savefig("results/result.png")
plt.show()