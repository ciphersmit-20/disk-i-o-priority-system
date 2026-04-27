# Experiment Log: Effect of Time Feature on Classification

---

## 🔹 Experiment E1: Without Time Feature

### Setup
- Features used: delta, type, size, lba, seek, queue_depth, wait, pattern
- Similarity method: Average similarity across dataset
- Threshold: 0.75

### Results
- CRITICAL: 13973
- NON_CRITICAL: 11

### Analysis
- Almost all requests were classified as CRITICAL
- Indicates that similarity was dominated by common patterns in the dataset
- No meaningful separation between critical and non-critical workloads

### Conclusion
- Dataset-wide similarity is not suitable for classification
- It measures "commonness" rather than "importance"

---

## 🔹 Experiment E2: With Time Feature Included

### Setup
- Features used: time, delta, type, size, lba, seek, queue_depth, wait, pattern
- Similarity method: Profile-based similarity
- Threshold: 0.7

### Results
- CRITICAL: 11995
- NON_CRITICAL: 1989

### Analysis
- Inclusion of time improved class distribution slightly
- However, similarity is influenced by temporal proximity
- Requests close in time appear similar regardless of behavior

### Conclusion
- Time introduces temporal bias rather than behavioral insight
- Not a reliable feature for identifying critical I/O patterns

---

## 🔹 Experiment E3: Average Similarity Without Time

### Setup
- Features used: delta, type, size, lba, seek, queue_depth, wait, pattern
- Similarity method: Average similarity across dataset
- Threshold: 0.7

### Results
- CRITICAL: 12577
- NON_CRITICAL: 1407

### Analysis
- Removing time slightly improved distribution compared to earlier experiments
- However, the model still heavily favors CRITICAL classification
- This indicates that similarity across the dataset captures common patterns rather than importance

### Conclusion
- Average similarity is insufficient for classification
- It does not distinguish between critical and non-critical workloads effectively

## 🔹 Experiment E4: Profile-Based Similarity Without Time

### Setup
- Features used: delta, type, size, lba, seek, queue_depth, wait, pattern
- Similarity method: Profile-based similarity
- Threshold: 0.7

### Results
- CRITICAL: 11188
- NON_CRITICAL: 2796

### Analysis
- Compared to average similarity, classification is more balanced
- The model now evaluates similarity against a predefined critical behavior
- This introduces a notion of importance rather than commonness

### Conclusion
- Profile-based similarity improves classification quality
- It provides a more meaningful distinction between critical and non-critical requests

## 🔹 Experiment E5: Threshold Tuning

### Objective
To analyze the impact of threshold selection on classification behavior.

### Results

| Threshold | CRITICAL | NON |
|----------|----------|-----|
| 0.5 | 12585 | 1399 |
| 0.6 | 12581 | 1403 |
| 0.7 | 11188 | 2796 |
| 0.8 | 9788 | 4196 |
| 0.9 | 1 | 13983 |

### Analysis
- Lower thresholds (0.5, 0.6) classify most requests as CRITICAL
- Mid-range threshold (0.7) provides balanced classification
- Higher threshold (0.8) increases strictness
- Very high threshold (0.9) leads to over-rejection of CRITICAL requests

### Conclusion
- Threshold significantly affects classification sensitivity
- A value of 0.7 provides an optimal balance between identifying critical requests and avoiding over-classification

## 🔹 Experiment E6: Performance-Based Threshold Validation

### Objective
To evaluate how threshold selection impacts system performance.

### Results

| Threshold | Avg Wait | Total Time |
|----------|----------|------------|
| 0.5 | 2.60e-05 | 9.66 |
| 0.6 | 2.60e-05 | 9.61 |
| 0.7 | 3.19e-05 | 9.58 |
| 0.8 | 3.80e-05 | 9.74 |
| 0.9 | 7.99e-05 | 9.57 |

### Analysis
- Low thresholds classify most requests as critical, reducing scheduling effectiveness
- High thresholds fail to prioritize important requests, increasing latency
- Mid-range thresholds provide a balance between responsiveness and prioritization

### Conclusion
Threshold = 0.7 provides the best trade-off between system responsiveness and effective prioritization.

# 🔹 Experiment E7: Latency Ratio Sensitivity Analysis

## 🎯 Objective

The objective of this experiment is to analyze the impact of different latency ratios between CRITICAL and NON_CRITICAL requests on system behavior and prioritization effectiveness.

---

## 🧠 Background

In the current system, latency is not measured from real hardware but is simulated to model prioritization effects.

Initially, fixed latency values were assigned:

- CRITICAL → lower latency  
- NON_CRITICAL → higher latency  

However, these values require justification. Therefore, instead of using arbitrary constants, we introduce a **latency ratio model**:

NON_CRITICAL latency = CRITICAL latency × ratio

This allows systematic evaluation of how prioritization strength affects system performance.

---

## ⚙️ Methodology

We conducted experiments by varying the latency ratio as follows:

| Ratio | Interpretation            |
|------|--------------------------|
| 2    | Weak prioritization      |
| 3    | Moderate prioritization  |
| 4    | Strong prioritization    |
| 5    | Aggressive prioritization|

For each ratio:
- Latency values were assigned based on the ratio  
- CDF (Cumulative Distribution Function) was plotted  
- Behavior of latency distribution was analyzed  

---

## 📊 Observations

- All curves exhibit step-like behavior due to discrete latency assignment  
- The percentile at which the jump occurs remains constant, indicating unchanged classification distribution  
- Increasing ratio increases the gap between CRITICAL and NON_CRITICAL latency  
- Ratio = 2 shows minimal separation  
- Ratio = 3 provides noticeable improvement  
- Ratio = 4 gives clear and effective separation  
- Ratio = 5 produces exaggerated and unrealistic behavior  

---

## 💥 Key Insight

Increasing the latency ratio amplifies the prioritization effect, but excessively high ratios lead to unrealistic system behavior.

---

## 📌 Result

Based on experimental analysis:

- Ratio 3–4 provides a balanced trade-off between effectiveness and realism  
- Ratio 4 is selected for further experiments as it offers clear prioritization without exaggeration  

---

---

## 📈 Result Visualization

The following graph shows the CDF curves for different latency ratios:

![Latency Ratio CDF](../results/ratio_cdf.png)

---

## 📊 Interpretation of Graph

- All curves show step-like behavior due to discrete latency assignment  
- The jump point (~80 percentile) remains constant, indicating fixed classification distribution  
- Increasing ratio increases vertical separation between CRITICAL and NON_CRITICAL latency  
- Ratio 2 → minimal separation  
- Ratio 3 → moderate separation  
- Ratio 4 → clear and effective separation  
- Ratio 5 → excessive gap, unrealistic behavior  

This visualization confirms that latency ratio directly controls the strength of prioritization.

---

## 🧠 Conclusion

This experiment demonstrates that latency values should not be arbitrarily chosen. Instead, they should be derived through sensitivity analysis to ensure meaningful and stable system behavior.

The results validate that:

- The system is sensitive to latency modeling  
- Prioritization effectiveness depends on latency differentiation  
- Controlled parameter tuning is necessary for realistic simulation  

---


##  Summary

Latency ratios were experimentally tuned to balance prioritization effectiveness and simulation realism.

---
## Final Insight

- Feature selection significantly impacts classification quality
- Behavioral features (delta, seek, pattern) are more meaningful than absolute time
- Time should be excluded in final model to avoid misleading similarity

---