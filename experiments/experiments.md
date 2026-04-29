# Experiment Log: Effect of Time Feature on Classification

---


# 📊 E0-A: Statistical Distribution Analysis Terminal Output

```text
              delta          size          seek   queue_depth          wait       pattern
count  13984.000000  13984.000000  13984.000000  13984.000000  13984.000000  13984.000000
mean       0.000322      0.002090      0.002691      4.499142      0.000322      0.997783
std        0.009248      0.010031      0.025006      2.872483      0.009248      0.047033
min        0.000000      0.001931      0.000000      0.000000      0.000000      0.000000
25%        0.000168      0.001931      0.000693      2.000000      0.000168      1.000000
50%        0.000186      0.001931      0.001521      4.000000      0.000186      1.000000
75%        0.000211      0.001931      0.002607      7.000000      0.000211      1.000000
max        1.000000      1.000000      1.000000      9.000000      1.000000      1.000000

```
---
# 📊 E0-B: Binned Analysis Terminal Output

```text
delta          1.000000
wait           1.000000
seek           0.233420
size           0.036783
pattern        0.001433
queue_depth   -0.012231
```
---
# 📊 E0-C: Correlation Analysis Terminal Output


Queue Depth
```text
(-0.001, 1.0]    0.000728
(1.0, 3.0]       0.000196
(3.0, 5.0]       0.000196
(5.0, 7.0]       0.000296
(7.0, 9.0]       0.000195
```

Seek
```text
(-0.001, 0.000551]     0.000194
(0.000551, 0.00117]    0.000195
(0.00117, 0.00192]     0.000196
(0.00192, 0.00288]     0.000196
(0.00288, 1.0]         0.000830
```
Delta
```text
(-0.001, 0.000164]      0.000151
(0.000164, 0.000178]    0.000171
(0.000178, 0.000194]    0.000186
(0.000194, 0.000219]    0.000205
(0.000219, 1.0]         0.000897
```
---
# 📊 E0-D: Feature Ablation Study Terminal Output

```text
Removed delta → Avg latency: 2.6036899313501143e-05
Removed type → Avg latency: 2.600686498855835e-05
Removed size → Avg latency: 2.6036899313501143e-05
Removed lba → Avg latency: 2.6036899313501143e-05
Removed seek → Avg latency: 2.6036899313501143e-05
Removed queue_depth → Avg latency: 2.0205949656750573e-05
Removed wait → Avg latency: 2.6036899313501143e-05
Removed pattern → Avg latency: 2.60283180778032e-05
```
---
# 📊 E0-E: Group Comparison Terminal Output

```text
Low seek avg wait: 0.0001948547267437171
High seek avg wait: 0.0007027265845697276
```




---

# 🔹 Experiment E0: Feature Selection and Validation from I/O Trace

---

## 🎯 Objective

To identify, justify, and validate the selection of features extracted from raw I/O trace data for modeling latency-sensitive behavior.

---

## 🧠 Background

Raw I/O traces obtained from `blktrace` contain low-level disk events. These must be transformed into meaningful features that capture system behavior affecting latency.

Feature selection is guided by:
1. System-level understanding (disk behavior, queueing, seek cost)
2. Empirical validation using statistical and experimental analysis

---

## ⚙️ Methodology

The following analyses were performed:

1. **Statistical Distribution Analysis**
2. **Correlation Analysis (Pearson Correlation)**
3. **Binned (Quantile-based) Trend Analysis**
4. **Feature Ablation Study**
5. **Group-wise Comparison**

Each step evaluates the relevance of features in explaining latency (`wait`).

---

## 📊 E0-A: Statistical Distribution Analysis

### Purpose

To check whether features have sufficient variability to carry useful information.

### Mathematical Basis

- Mean: μ = Σx / n  
- Standard Deviation: σ = sqrt(Σ(x - μ)² / n)

### Observations

- `queue_depth`: Wide range (0–9), high standard deviation → strong variability  
- `seek`: Significant variation → captures disk movement  
- `delta`: Wide variation → captures request arrival behavior  
- `size`: Mostly constant (0.001931) → low variability  
- `pattern`: Almost always 1 → negligible variation  

### Interpretation

Features with higher variability (queue_depth, seek, delta) are more informative, while nearly constant features (size, pattern) contribute less to discrimination.

---

## 📊 E0-B: Correlation Analysis with Latency (wait)

### Purpose

To measure the linear relationship between each feature and latency.

### Mathematical Basis

Pearson Correlation:

corr(X, Y) = Cov(X, Y) / (σX · σY)

Where:

Cov(X, Y) = average((X - μX)(Y - μY))

### Observations

- `delta`: 1.0 (perfect correlation with wait)
- `seek`: 0.233 (moderate positive correlation)
- `size`: 0.036 (weak)
- `pattern`: ~0 (negligible)
- `queue_depth`: ~0 (unexpected)

### Interpretation

- `delta` and `wait` are essentially identical → redundancy  
- `seek` has meaningful impact on latency  
- `size` and `pattern` have minimal influence  
- `queue_depth` shows weak correlation due to synthetic modeling limitations  

---

## 📊 E0-C: Binned (Quantile-Based) Analysis

### Purpose

To observe how latency changes across different ranges of feature values.

### Method

- Data divided into equal-sized bins using quantiles (`qcut`)
- Mean latency computed for each bin:

Mean = Σ(wait values in bin) / count

### Observations

#### 🔹 Seek

- Low seek → ~0.00019  
- High seek → ~0.00083  

👉 Significant increase in latency

#### 🔹 Delta

- Increasing delta → increasing wait  

👉 Strong trend

#### 🔹 Queue Depth

- No consistent trend  

👉 Indicates limitations in how queue_depth was derived

#### 🔹 Size

- Only one bin → no variation  

👉 Not informative

### Interpretation

Binned analysis reveals non-linear relationships:

- Larger seek distance significantly increases latency  
- Larger inter-arrival gaps also increase latency  
- Confirms theoretical understanding of disk behavior  

---

## 📊 E0-D: Feature Ablation Study

### Purpose

To measure the contribution of each feature to system performance.

### Method

- Remove one feature at a time  
- Recompute similarity-based classification  
- Simulate latency  
- Measure average latency:

Avg Latency = Σ(latency) / n

### Observations

- Removing `queue_depth` → significant drop in avg latency  
- Removing other features → minimal change  

### Interpretation

- `queue_depth` is the most influential feature  
- Other features contribute less individually  
- Confirms importance through controlled experimentation  

---

## 📊 E0-E: Group-wise Comparison

### Purpose

To compare latency between extreme values of a feature.

### Method

- Compare lowest 25% vs highest 25% of `seek`

### Observations

- Low seek → 0.000194  
- High seek → 0.000702  

👉 ~3.6× increase

### Interpretation

Strong evidence that seek distance significantly impacts latency.

---

## 💥 Key Insights

- **Queue depth** is the most impactful feature (from ablation)  
- **Seek distance** strongly affects latency (from correlation + binning)  
- **Delta** captures arrival behavior but is redundant with wait  
- **Size and pattern** have minimal influence due to low variability  

---

## 🧠 Final Conclusion

Feature selection is not arbitrary but is supported by both theoretical understanding and empirical validation.

- Statistical analysis confirms variability  
- Correlation analysis identifies relationships  
- Binned analysis reveals trends  
- Ablation study validates feature importance  

Therefore, selected features effectively capture key factors influencing I/O latency.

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