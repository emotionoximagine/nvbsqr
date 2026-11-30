#!/usr/bin/env python3
# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""
stats.py — honesty tools for the sweep results.

Two questions this answers:
  1. My best configuration out of N shows Sharpe X. How much of that is luck?
     -> expected_max_sharpe() and deflated_sharpe()
  2. How uncertain is that Sharpe?
     -> block_bootstrap_sharpe_ci()

Run `python3 stats.py` to reproduce the worked example from the project spec
(expected max Sharpe 0.97, DSR 0.76). If those two numbers print, the math is
wired correctly and you can trust it on your own data.

Reference: Bailey & Lopez de Prado (2014), "The Deflated Sharpe Ratio".
"""

import numpy as np
from scipy import stats

EULER_MASCHERONI = 0.5772156649015329
TRADING_DAYS = 252


# ---------------------------------------------------------------- Sharpe

def sharpe(returns, periods_per_year=TRADING_DAYS, rf=0.0):
    """Annualized Sharpe from a series of periodic (e.g. daily) returns."""
    r = np.asarray(returns, dtype=float)
    r = r[~np.isnan(r)]
    excess = r - rf / periods_per_year
    sd = excess.std(ddof=1)
    if sd == 0:
        return np.nan
    return excess.mean() / sd * np.sqrt(periods_per_year)


# ------------------------------------------------- expected max under null

def expected_max_sharpe(sigma_sr, n_trials):
    """
    Expected maximum Sharpe across n_trials strategies that ALL have zero true
    edge, given that the trial Sharpes are spread by sigma_sr.

        SR0 = sigma_sr * [ (1-g) * Phi^-1(1 - 1/N) + g * Phi^-1(1 - 1/(N*e)) ]

    sigma_sr and the result are in the SAME units you passed in: if your trial
    Sharpes are annualized, SR0 is annualized too.
    """
    if n_trials < 2:
        raise ValueError("n_trials must be >= 2")
    g = EULER_MASCHERONI
    a = stats.norm.ppf(1.0 - 1.0 / n_trials)
    b = stats.norm.ppf(1.0 - 1.0 / (n_trials * np.e))
    return sigma_sr * ((1.0 - g) * a + g * b)


def deflated_sharpe(sr_hat, sr0, n_obs, skew=0.0, kurtosis=3.0):
    """
    Probability that the true Sharpe exceeds the benchmark sr0, given that the
    observed sr_hat was the best of many trials.

        DSR = Phi( (SR - SR0) * sqrt(T-1) / sqrt(1 - g3*SR + (g4-1)/4 * SR^2) )

    IMPORTANT: sr_hat, sr0 and n_obs must share one frequency. If your Sharpes
    are annualized and your returns are daily, divide both Sharpes by sqrt(252)
    first — or use deflated_sharpe_annual() below, which does it for you.

    kurtosis is RAW (normal = 3), not excess.
    """
    num = (sr_hat - sr0) * np.sqrt(n_obs - 1)
    den = np.sqrt(1.0 - skew * sr_hat + (kurtosis - 1.0) / 4.0 * sr_hat ** 2)
    return float(stats.norm.cdf(num / den))


def deflated_sharpe_annual(sr_annual, sigma_sr_annual, n_trials, returns,
                           periods_per_year=TRADING_DAYS):
    """
    Convenience wrapper: give it annualized numbers and the daily return series,
    get back a dict with every intermediate value so you can show your work.
    """
    r = np.asarray(returns, dtype=float)
    r = r[~np.isnan(r)]
    n_obs = len(r)
    scale = np.sqrt(periods_per_year)

    sr0_annual = expected_max_sharpe(sigma_sr_annual, n_trials)
    sr_p = sr_annual / scale
    sr0_p = sr0_annual / scale
    g3 = float(stats.skew(r))
    g4 = float(stats.kurtosis(r, fisher=False))  # raw kurtosis

    dsr = deflated_sharpe(sr_p, sr0_p, n_obs, skew=g3, kurtosis=g4)
    return {
        "n_trials": n_trials,
        "sigma_sr_annual": sigma_sr_annual,
        "expected_max_sharpe_annual": sr0_annual,
        "observed_sharpe_annual": sr_annual,
        "n_obs": n_obs,
        "skew": g3,
        "kurtosis_raw": g4,
        "deflated_sharpe": dsr,
    }


# ------------------------------------------------------- block bootstrap

def block_bootstrap_sharpe_ci(returns, block=20, n_boot=10_000, alpha=0.05,
                              periods_per_year=TRADING_DAYS, seed=0):
    """
    Confidence interval for the Sharpe, resampling BLOCKS of consecutive returns
    so serial correlation and volatility clustering survive the resampling.

    block=20 is roughly one trading month. Returns (low, high, all_sharpes).
    """
    r = np.asarray(returns, dtype=float)
    r = r[~np.isnan(r)]
    T = len(r)
    if T < block * 2:
        raise ValueError("series too short for this block size")

    rng = np.random.default_rng(seed)
    n_blocks = int(np.ceil(T / block))
    max_start = T - block
    out = np.empty(n_boot)

    for i in range(n_boot):
        starts = rng.integers(0, max_start + 1, size=n_blocks)
        sample = np.concatenate([r[s:s + block] for s in starts])[:T]
        out[i] = sharpe(sample, periods_per_year)

    lo, hi = np.nanpercentile(out, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(lo), float(hi), out


# ------------------------------------------------------------------ demo

if __name__ == "__main__":
    print("Worked example from the project spec")
    print("-" * 52)

    N, SIGMA = 912, 0.30
    sr0 = expected_max_sharpe(SIGMA, N)
    print(f"  trials N                       = {N}")
    print(f"  spread of trial Sharpes        = {SIGMA:.2f}")
    print(f"  Phi^-1(1 - 1/N)                = {stats.norm.ppf(1 - 1/N):.3f}")
    print(f"  Phi^-1(1 - 1/(N*e))            = {stats.norm.ppf(1 - 1/(N*np.e)):.3f}")
    print(f"  EXPECTED MAX SHARPE, NO EDGE   = {sr0:.3f}   (spec says 0.97)")
    print()

    sr_annual, T, g3, g4 = 1.20, 2520, -0.2, 6.0
    sr_p, sr0_p = sr_annual / np.sqrt(252), sr0 / np.sqrt(252)
    dsr = deflated_sharpe(sr_p, sr0_p, T, skew=g3, kurtosis=g4)
    print(f"  observed Sharpe (annual)       = {sr_annual:.2f}  -> daily {sr_p:.4f}")
    print(f"  benchmark SR0   (annual)       = {sr0:.2f}  -> daily {sr0_p:.4f}")
    print(f"  observations T                 = {T}")
    print(f"  skew {g3}, raw kurtosis {g4}")
    print(f"  DEFLATED SHARPE                = {dsr:.3f}   (spec says 0.76)")
    print()
    print("  Read: only ~{:.0%} confidence the true Sharpe beats what".format(dsr))
    print("  the best of 912 lucky-but-edgeless configurations would show.")
