# I/O Prioritization System

## Overview
This project implements a similarity-based I/O prioritization system inspired by research systems like Heimdall.

## Features
- I/O trace collection using blktrace
- Feature engineering for I/O requests
- Similarity-based classification (CRITICAL / NON_CRITICAL)
- Priority-based scheduling simulation
- Latency modeling:
  - Baseline (fixed)
  - Ratio-based
  - Feature-based (final model)
- Performance evaluation using CDF plots

## Experiments
- Threshold tuning
- Feature importance
- Latency ratio sensitivity (E7)
- Feature-based latency modeling (E8)

## Tech Stack
- Python
- Pandas, NumPy, Matplotlib
- Linux (blktrace, fio)

## Key Insight
Transition from fixed latency → feature-driven latency significantly improves realism.

## Future Work
- Real-time kernel integration
- ML-based classification (like Heimdall)
