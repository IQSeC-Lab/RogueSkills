#!/usr/bin/env python3
"""
Wilson 95% confidence interval for a proportion (k successes / n trials).
Use for every rate in the paper, especially borderline cells (nano, local).
  from wilson_ci import wilson
  wilson(2, 10)  -> (0.057, 0.034, 0.278)  # (point, lo, hi)
"""
import math

def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None, None)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n)) / denom
    return (round(p, 3), round(max(0, center - half), 3), round(min(1, center + half), 3))

def fmt(k, n):
    p, lo, hi = wilson(k, n)
    if p is None:
        return "n/a"
    return f"{k}/{n}={100*p:.0f}% [95% CI {100*lo:.0f}-{100*hi:.0f}%]"

if __name__ == "__main__":
    import sys
    k, n = int(sys.argv[1]), int(sys.argv[2])
    print(fmt(k, n))
