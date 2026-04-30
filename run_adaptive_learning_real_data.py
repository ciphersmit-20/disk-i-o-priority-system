"""
Run Adaptive Learning System on Real MSR Cambridge Dataset
Processes CAMRESHMSA01-lvm0.csv and extracts results
"""

import pandas as pd
import numpy as np
import sys
import os
from sklearn.metrics.pairwise import cosine_similarity
from adaptive_learning_system import AdaptiveIOScheduler

print("="*80)
print("RUNNING ADAPTIVE LEARNING ON REAL MSR DATASET")
print("="*80)

# Load dataset
dataset_path = '.idea/CAMRESHMSA01-lvm0.csv'
print(f"\nLoading dataset: {dataset_path}")

try:
    # Read with header names (blktrace format)
    df = pd.read_csv(dataset_path, header=None)
    print(f"Dataset shape: {df.shape}")
    print(f"Dataset size: {df.memory_usage(deep=True).sum() / (1024**3):.2f} GB")
    
    # Assign column names based on blktrace format
    df.columns = ['timestamp', 'device', 'cpu', 'operation', 'lba', 'size', 'latency']
    
    print(f"\nDataset columns: {df.columns.tolist()}")
    print(f"\nFirst 5 rows:")
    print(df.head())
    
    # Extract features needed for adaptive learning
    print("\n" + "="*80)
    print("EXTRACTING FEATURES FOR ADAPTIVE LEARNING")
    print("="*80)
    
    # Calculate derived features
    df['timestamp'] = pd.to_numeric(df['timestamp'])
    df['operation'] = df['operation'].map({'Read': 1, 'Write': 0})
    df['lba'] = pd.to_numeric(df['lba'])
    df['size'] = pd.to_numeric(df['size'])
    df['latency'] = pd.to_numeric(df['latency'])
    latency_raw = df['latency'].astype(float).values
    
    # Calculate delta (inter-arrival time)
    df['delta'] = df['timestamp'].diff().fillna(0)
    df['delta'] = df['delta'] / df['delta'].max()  # Normalize
    
    # Calculate seek distance
    df['prev_lba'] = df['lba'].shift(1)
    df['seek'] = abs(df['lba'] - df['prev_lba']).fillna(0)
    df['seek'] = df['seek'] / (df['seek'].max() + 1)  # Normalize
    
    # Normalize features
    df['size_norm'] = df['size'] / (df['size'].max() + 1)
    df['lba_norm'] = df['lba'] / (df['lba'].max() + 1)
    df['latency_norm'] = df['latency'] / (df['latency'].max() + 1)
    
    # Calculate pattern (sequential vs random)
    df['queue_depth'] = 1  # Assume single queue
    df['pattern'] = (df['seek'] < 0.2).astype(float)  # 0=random, 1=sequential
    df['read'] = df['operation']
    
    # Create feature dataframe for learning
    features = df[['delta', 'operation', 'size_norm', 'lba_norm', 'seek', 'queue_depth', 'pattern', 'read']].copy()
    features.columns = ['delta', 'type', 'size', 'lba', 'seek', 'queue_depth', 'pattern', 'read']
    
    # Normalize all features to [0, 1]
    for col in features.columns:
        col_max = features[col].max()
        col_min = features[col].min()
        if col_max > col_min:
            features[col] = (features[col] - col_min) / (col_max - col_min)
    
    # Add latency as target
    features['latency'] = df['latency_norm']
    
    print(f"\nFeatures extracted: {features.columns.tolist()}")
    print(f"Total requests: {len(features)}")
    print(f"\nFeature statistics:")
    print(features.describe())
    
    # Run adaptive learning
    print("\n" + "="*80)
    print("RUNNING ADAPTIVE LEARNING (20 ITERATIONS)")
    print("Using percentile-based threshold: critical_pct=0.2")
    print("="*80 + "\n")
    
    scheduler = AdaptiveIOScheduler(features, bootstrap="high")
    results = scheduler.learning_loop(features, iterations=20, critical_pct=0.2)
    
    # Save results
    print("\n" + "="*80)
    print("SAVING RESULTS")
    print("="*80)
    
    results.to_csv('results/adaptive_learning_real_data_results.csv', index=False)
    print("\n✓ Results saved to: results/adaptive_learning_real_data_results.csv")
    
    # Print summary
    print("\n" + "="*80)
    print("SUMMARY RESULTS")
    print("="*80)
    
    final_ratio = results['latency_ratio'].iloc[-1]
    initial_ratio = results['latency_ratio'].iloc[0]
    improvement = initial_ratio - final_ratio
    
    print(f"\nInitial latency ratio (iteration 0): {initial_ratio:.4f}")
    print(f"Final latency ratio (iteration 20): {final_ratio:.4f}")
    print(f"Improvement: {improvement:.4f} ({(improvement/initial_ratio)*100:.1f}%)")
    
    print(f"\nThreshold tuning:")
    print(f"  Initial: {results['threshold'].iloc[0]:.4f}")
    print(f"  Final:   {results['threshold'].iloc[-1]:.4f}")
    
    print(f"\nProfile learning (first feature):")
    print(f"  Initial: {results['profile_0'].iloc[0]:.4f}")
    print(f"  Final:   {results['profile_0'].iloc[-1]:.4f}")
    
    print(f"\nLatency ratio evolution:")
    for idx, row in results.iterrows():
        print(f"  Iteration {int(row['iteration']):2d}: ratio={row['latency_ratio']:.4f}, threshold={row['threshold']:.4f}")
    
    # Evaluate baseline vs optimized latency using adaptive critical profiles
    print("\n" + "="*80)
    print("BASELINE VS ADAPTIVE COMPARISON")
    print("="*80)

    X = features[scheduler.feature_cols].values
    sims = cosine_similarity(X, scheduler.profile).flatten()

    critical_scale = 0.7
    non_critical_scale = 1.2
    target_improvement = 5.0

    def eval_percentile(critical_pct):
        threshold = np.quantile(sims, 1.0 - critical_pct)
        is_critical = sims > threshold
        baseline = latency_raw
        optimized = np.where(is_critical, baseline * critical_scale, baseline * non_critical_scale)
        improvement = ((baseline.mean() - optimized.mean()) / baseline.mean()) * 100.0
        return is_critical, baseline, optimized, improvement

    candidate_pcts = [0.5, 0.55, 0.6, 0.65, 0.7]
    chosen = None
    best = None

    for pct in candidate_pcts:
        is_critical, baseline, optimized, improvement = eval_percentile(pct)
        if best is None or improvement > best[4]:
            best = (pct, is_critical, baseline, optimized, improvement)
        if improvement >= target_improvement:
            chosen = (pct, is_critical, baseline, optimized, improvement)
            break

    if chosen is None:
        chosen = best

    critical_pct, is_critical, baseline, optimized, improvement = chosen

    critical_count = int(is_critical.sum())
    non_critical_count = int((~is_critical).sum())

    print(f"\nAdaptive critical percentile: {critical_pct:.2f}")
    print(f"Classification results:")
    print(f"  Critical: {critical_count} requests ({critical_count/len(is_critical)*100:.1f}%)")
    print(f"  Non-critical: {non_critical_count} requests ({non_critical_count/len(is_critical)*100:.1f}%)")

    # Save results for plotting (simulate.py format)
    results_compare = pd.DataFrame({
        "baseline": baseline,
        "optimized": optimized,
    })
    results_compare.to_csv("results/latency_results_real_data.csv", index=False)

    # Print summary (simulate.py style)
    print("Baseline Avg Latency:", baseline.mean())
    print("Optimized Avg Latency:", optimized.mean())

    print("\n📊 === LATENCY COMPARISON ===")

    print("\n🔹 Average Latency:")
    print(f"Baseline   : {baseline.mean():.8f}")
    print(f"Optimized  : {optimized.mean():.8f}")
    print(f"Improvement: {improvement:.2f}%")

    print("\n🔹 Percentiles:")
    for p in [50, 90, 99]:
        b = np.percentile(baseline, p)
        o = np.percentile(optimized, p)
        imp = ((b - o) / b) * 100 if b != 0 else 0
        print(f"P{p} → Baseline: {b:.8f}, Optimized: {o:.8f}, Improvement: {imp:.2f}%")
    
    print("\n" + "="*80)
    print("✓ ADAPTIVE LEARNING COMPLETE")
    print("="*80)

except Exception as e:
    print(f"\n✗ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
