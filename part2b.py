import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
from simulator import simulate


def plot_comparison(replication_means, names, filename):
    # Each dot represents the mean waiting time from one replication.
    data = [replication_means[name] for name in names]
    positions = np.arange(1, len(names) + 1)
    plt.figure(figsize=(8, 5))
    plt.boxplot(data, positions=positions, widths=0.36, showfliers=False)

    # Small horizontal offsets make overlapping points easier to see.
    rng = np.random.default_rng(42)
    colors = {'Baseline': 'tab:blue', 'Option A': 'tab:orange',
              'Option B': 'tab:green'}
    for position, name, values in zip(positions, names, data):
        offsets = rng.uniform(-0.15, 0.15, len(values))
        plt.scatter(position + offsets, values, s=19, alpha=0.6,
                    color=colors[name], zorder=3)
        plt.annotate(f'Mean: {np.mean(values):.1f} min',
                     (position, np.max(values)), xytext=(0, 10),
                     textcoords='offset points', ha='center', fontsize=10)

    plt.xticks(positions, names)
    plt.ylabel('Mean waiting time per replication (min)')
    if len(names) == 2:
        plt.title('Baseline vs Option B (close-up)')
    else:
        plt.title('Waiting time across 40 independent replications')
    plt.margins(y=0.15)
    plt.grid(axis='y', alpha=0.25)
    plt.tight_layout()
    plt.savefig(filename + '.pdf')
    plt.savefig(filename + '.png', dpi=300)
    plt.close()


def main():
    # Parameters from Part 1 and the assignment
    arrival_rate = 4.2336441667  # Confirmed in Part 1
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

    # Figures 1 and 2: Overall comparison and a closer look at Option B
    plot_comparison(replication_means, ['Baseline', 'Option A', 'Option B'],
                    'part2b_comparison')
    plot_comparison(replication_means, ['Baseline', 'Option B'],
                    'part2b_closeup')

    # Figure 3: Mean waiting time of each passenger across the 40 runs
    plt.figure(figsize=(8, 5))
    passenger_indices = np.arange(1, num_passengers + 1)

    for name, waiting_times in all_waiting_times.items():
        mean_by_passenger = np.mean(waiting_times, axis=0)
        line_style = '--' if name == 'Option B' else '-'
        plt.plot(passenger_indices, mean_by_passenger, label=name,
                 linestyle=line_style, linewidth=1.8)

    plt.xlabel('Passenger arrival index')
    plt.ylabel('Mean waiting time across replications (min)')
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig('part2b_transient.pdf')
    plt.savefig('part2b_transient.png', dpi=300)
    plt.close()


    # Bonus: investigate how many parallel servers are needed for stability.
    server_counts = [1, 2, 3, 4, 5, 6]
    minimum_servers = int(np.floor(arrival_rate * service_mean)) + 1
    service_std = scenarios['Baseline'][1]

    # Reuse the simulations already performed for one and two servers.
    bonus_means = {
        1: replication_means['Baseline'],
        2: replication_means['Option A']
    }

    # Only simulate the four additional server configurations.
    for num_servers in server_counts[2:]:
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
            mean_waits.append(np.mean(waits))
        bonus_means[num_servers] = np.array(mean_waits)

    # Calculate the mean, confidence interval and stability for each configuration.
    results = []
    for num_servers, mean_waits in bonus_means.items():
        mean_wait = np.mean(mean_waits)
        sd = np.std(mean_waits, ddof=1)
        standard_error = sd / np.sqrt(num_replications)
        critical_value = stats.t.ppf(1 - alpha / 2, num_replications - 1)
        margin = critical_value * standard_error
        utilization = arrival_rate * service_mean / num_servers

        results.append({
            'servers': num_servers,
            'utilization': utilization,
            'mean': mean_wait,
            'sd': sd,
            'CI_low': mean_wait - margin,
            'CI_high': mean_wait + margin,
            'stable': utilization < 1
        })

    print('\nBonus experiment:')
    summary = pd.DataFrame(results)
    summary['reduction_pct'] = 100 * (summary['mean'].iloc[0] - summary['mean']) / summary['mean'].iloc[0]
    print(summary.to_string(index=False))
    summary.to_csv('part2b_bonus_summary.csv', index=False)
    pd.DataFrame(bonus_means).to_csv('part2b_bonus_replications.csv', index=False)

    # Plot on a logarithmic scale so that short waits remain visible.
    plt.figure(figsize=(8, 5))
    plt.axvspan(minimum_servers - 0.5, 6.35, alpha=0.08, color='green', label='Stable region')
    plt.errorbar(summary['servers'], summary['mean'],
                 yerr=summary['CI_high'] - summary['mean'],
                 fmt='o-', capsize=4, label='Mean and 95% CI')

    for _, row in summary.iterrows():
        plt.annotate(f"{row['mean']:.2f}", (row['servers'], row['mean']),
                     xytext=(0, 10), textcoords='offset points', ha='center')

    plt.yscale('log')
    plt.xticks(server_counts)
    plt.xlim(0.65, 6.35)
    plt.ylim(summary['CI_low'].min() / 2, summary['CI_high'].max() * 2)
    plt.xlabel('Number of parallel servers')
    plt.ylabel('Mean waiting time (min, log scale)')
    plt.title('Effect of additional security servers')
    plt.grid(axis='y', which='both', alpha=0.2)
    plt.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig('part2b_bonus.pdf')
    plt.savefig('part2b_bonus.png', dpi=300)
    plt.close()


if __name__ == '__main__':
    main()
