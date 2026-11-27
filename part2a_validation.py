"""Assignment 2, Part 2A: validate M/G/1. Run alongside simulator.py."""
from pathlib import Path
import csv
import numpy as np
from scipy import stats
from simulator import simulate

SERVICE_MEAN = 1.0
SERVICE_STD = 0.25
TARGET_RHO = 0.85
ARRIVAL_RATE = TARGET_RHO / SERVICE_MEAN
REPLICATIONS = 40
NUM_PASSENGERS = 50_000  # total, including warm-up
WARMUP = 1_000
ALPHA = 0.05
SEED = 2026


def main():
    rho = ARRIVAL_RATE * SERVICE_MEAN
    assert rho < 1
    # Use nominal moments, as required by the assignment.
    theory = ARRIVAL_RATE * (SERVICE_MEAN**2 + SERVICE_STD**2) / (2 * (1 - rho))
    seeds = np.random.SeedSequence(SEED).spawn(REPLICATIONS)
    means = np.array([
        simulate(arrival_rate=ARRIVAL_RATE, service_mean=SERVICE_MEAN,
                 service_std=SERVICE_STD, num_servers=1,
                 num_passengers=NUM_PASSENGERS, warmup=WARMUP,
                 seed=seed).mean()
        for seed in seeds
    ])
    mean = float(means.mean())
    sd = float(means.std(ddof=1))
    se = sd / np.sqrt(REPLICATIONS)
    t_stat, p = stats.ttest_1samp(means, popmean=theory)
    margin = stats.t.ppf(1 - ALPHA / 2, REPLICATIONS - 1) * se
    low, high = mean - margin, mean + margin
    conclusion = 'Reject H0' if p < ALPHA else 'Fail to reject H0'
    print(f'Arrival rate: {ARRIVAL_RATE:.4f} passengers/min; rho: {rho:.4f}')
    print(f'Replications: {REPLICATIONS}; passengers: {NUM_PASSENGERS}; warm-up: {WARMUP}')
    print(f'Theoretical mean: {theory:.6f} min')
    print(f'Simulated mean: {mean:.6f} min')
    print(f'SD of replication means: {sd:.6f} min')
    print(f'95% CI: [{low:.6f}, {high:.6f}] min')
    print(f't-statistic: {t_stat:.6f}; p-value: {p:.6f}')
    print(f'Conclusion: {conclusion} (alpha={ALPHA})')
    output = Path(__file__).resolve().parent
    with (output / 'part2a_replications.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['replication', 'mean_wait_min'])
        writer.writerows(enumerate(means, 1))
    with (output / 'part2a_summary.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['arrival_rate', 'rho', 'replications', 'num_passengers', 'warmup', 'seed', 'theoretical_mean', 'simulated_mean', 'sd', 'ci_low', 'ci_high', 't_statistic', 'p_value', 'conclusion'])
        writer.writerow([ARRIVAL_RATE, rho, REPLICATIONS, NUM_PASSENGERS, WARMUP, SEED, theory, mean, sd, low, high, t_stat, p, conclusion])


if __name__ == '__main__':
    main()
