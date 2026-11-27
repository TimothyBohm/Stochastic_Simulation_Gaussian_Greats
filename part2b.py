import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
from simulator import simulate


def main():
    # Parameters from Part 1 and the assignment
    arrival_rate = 4.2336441667  # Confirm this with the Part 1 result
    service_mean = 1.0
    num_replications = 40
    num_passengers = 3000
    alpha = 0.05

    # Each tuple contains (number of servers, service standard deviation)
    scenarios = {
        'Baseline': (1, 0.25),
        'Option A': (2, 0.25),
        'Option B': (1, 0.10)
    }

    all_waiting_times = {}
    replication_means = {}
    seed = 2026

    # Run 40 independent simulations for each scenario
    for name, (num_servers, service_std) in scenarios.items():
        waiting_times = []
        mean_waits = []

        for replication in range(num_replications):
            waits = simulate(
                arrival_rate=arrival_rate,
                service_mean=service_mean,
                service_std=service_std,
                num_servers=num_servers,
                num_passengers=num_passengers,
                warmup=0,
                seed=seed
            )
            seed += 1

            waiting_times.append(waits)
            mean_waits.append(np.mean(waits))

        all_waiting_times[name] = np.array(waiting_times)
        replication_means[name] = np.array(mean_waits)

    baseline_mean = np.mean(replication_means['Baseline'])
    results = []

    # Calculate statistics using the 40 independent replication means
    for name, mean_waits in replication_means.items():
        mean_wait = np.mean(mean_waits)
        std = np.std(mean_waits, ddof=1)
        standard_error = std / np.sqrt(num_replications)
        critical_value = stats.t.ppf(1 - alpha / 2, num_replications - 1)
        margin = critical_value * standard_error
        utilization = arrival_rate * service_mean / scenarios[name][0]
        reduction = 100 * (baseline_mean - mean_wait) / baseline_mean

        # One-sided Welch's t-test: is the intervention better than baseline?
        if name == 'Baseline':
            p_value = np.nan
        else:
            test = stats.ttest_ind(
                mean_waits,
                replication_means['Baseline'],
                equal_var=False,
                alternative='less'
            )
            p_value = test.pvalue

            if p_value < alpha:
                print(name + ': significant improvement')
            else:
                print(name + ': no significant improvement detected')

        results.append({
            'scenario': name,
            'utilization': utilization,
            'mean': mean_wait,
            'sd': std,
            'CI_low': mean_wait - margin,
            'CI_high': mean_wait + margin,
            'p': p_value,
            'reduction_pct': reduction
        })

    # Save the results and the individual replication means
    summary = pd.DataFrame(results)
    print(summary.to_string(index=False))
    summary.to_csv('part2b_summary.csv', index=False)
    pd.DataFrame(replication_means).to_csv('part2b_replications.csv', index=False)

    # Figure 1: Compare the replication means of the three scenarios
    plt.figure(figsize=(8, 5))
    plt.boxplot(list(replication_means.values()))
    plt.xticks([1, 2, 3], list(replication_means.keys()))
    plt.ylabel('Mean waiting time per replication (min)')
    plt.grid(axis='y', alpha=0.25)
    plt.tight_layout()
    plt.savefig('part2b_comparison.pdf')
    plt.close()

    # Figure 2: Mean waiting time of each passenger across the 40 runs
    plt.figure(figsize=(8, 5))
    passenger_indices = np.arange(1, num_passengers + 1)

    for name, waiting_times in all_waiting_times.items():
        mean_by_passenger = np.mean(waiting_times, axis=0)
        plt.plot(passenger_indices, mean_by_passenger, label=name)

    plt.xlabel('Passenger arrival index')
    plt.ylabel('Mean waiting time across replications (min)')
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig('part2b_transient.pdf')
    plt.close()


if __name__ == '__main__':
    main()
