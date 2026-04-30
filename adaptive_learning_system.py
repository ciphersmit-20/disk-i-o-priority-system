import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


class AdaptiveIOScheduler:
    """Adaptive I/O prioritization using similarity + learning loop."""

    def __init__(self, df, alpha=0.3, threshold=0.7, seed=42, bootstrap="low"):
        self.alpha = alpha
        self.threshold = threshold
        self.rng = np.random.default_rng(seed)
        self.bootstrap = bootstrap
        self.feature_cols = [
            "delta",
            "type",
            "size",
            "lba",
            "seek",
            "queue_depth",
            "pattern",
            "read",
        ]
        self.profile = self._initialize_profile(df)

    def _initialize_profile(self, df):
        """Bootstrap profile from lowest-latency requests (bottom 20%)."""
        if "latency" not in df.columns:
            raise ValueError("Input dataframe must include 'latency' column")

        count = max(1, int(0.2 * len(df)))
        if self.bootstrap == "high":
            base = df.nlargest(count, "latency")
        else:
            base = df.nsmallest(count, "latency")
        return base[self.feature_cols].mean().values.reshape(1, -1)

    def classify(self, df, critical_pct=None):
        """Classify requests via cosine similarity to learned profile."""
        X = df[self.feature_cols].values
        sims = cosine_similarity(X, self.profile).flatten()

        if critical_pct is not None:
            if not 0.0 < critical_pct < 1.0:
                raise ValueError("critical_pct must be between 0 and 1")
            # Keep the top percentile as critical to avoid collapse.
            self.threshold = np.quantile(sims, 1.0 - critical_pct)

        return (sims > self.threshold).astype(int)

    def measure_performance(self, df, priority):
        """Compute latency ratio: critical / non-critical (lower is better)."""
        critical = df.loc[priority == 1, "latency"]
        non_critical = df.loc[priority == 0, "latency"]

        if len(critical) == 0 or len(non_critical) == 0:
            return np.nan

        return critical.mean() / non_critical.mean()

    def update_profile(self, df, priority):
        """EMA update using critical samples from current iteration."""
        critical_df = df.loc[priority == 1]
        if len(critical_df) == 0:
            return self.profile

        observed = critical_df[self.feature_cols].mean().values.reshape(1, -1)
        self.profile = (1 - self.alpha) * self.profile + self.alpha * observed
        return self.profile

    def adjust_threshold(self, ratio, target=0.5, step=0.02):
        """Feedback control: shift threshold toward target ratio."""
        if np.isnan(ratio):
            return self.threshold

        if ratio > target + 0.05:
            self.threshold = max(0.0, self.threshold - step)
        elif ratio < target - 0.05:
            self.threshold = min(1.0, self.threshold + step)
        return self.threshold

    def learning_loop(self, df, iterations=20, target_ratio=0.5, critical_pct=None):
        """Run adaptive learning loop for N iterations."""
        history = []

        for i in range(iterations):
            priority = self.classify(df, critical_pct=critical_pct)
            ratio = self.measure_performance(df, priority)
            self.update_profile(df, priority)
            if critical_pct is None:
                self.adjust_threshold(ratio, target=target_ratio)

            row = {
                "iteration": i,
                "latency_ratio": ratio,
                "threshold": self.threshold,
            }
            for idx, val in enumerate(self.profile.flatten()):
                row[f"profile_{idx}"] = val
            history.append(row)

        return pd.DataFrame(history)
