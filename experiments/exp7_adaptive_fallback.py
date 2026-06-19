import csv
import os
import numpy as np
import matplotlib.pyplot as plt

from config import RESULTS_RAW, RESULTS_PLOTS, CONFIG
from models.protocol_model import simulate_session
from models.qkd_model import QKDResourcePool



# Simulation-based adaptive fallback validation under QKD outage window.
def run_exp7():

    n_batches = 21
    sessions_per_batch = max(40, CONFIG['sessions_per_setting'] // 4)

    # QKD outage window (middle section)
    outage_start = 7
    outage_end = 13   # inclusive

    x = np.arange(n_batches)

    proposed_hybrid_success_rates = []
    no_fallback_hybrid_success_rates = []
    proposed_hybrid_resilience_scores = []
    no_fallback_hybrid_resilience_scores = []

    csv_path = os.path.join(RESULTS_RAW, 'exp7_adaptive_fallback_timeline.csv')

    with open(csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            'batch',
            'qkd_usable',
            'proposed_hybrid_success_rate',
            'no_fallback_hybrid_success_rate',
            'proposed_hybrid_security_resilience',
            'no_fallback_hybrid_security_resilience'
        ])

        for b in range(n_batches):
            qkd_available = not (outage_start <= b <= outage_end)

            proposed_hybrid_batch_successes = []
            no_fallback_hybrid_batch_successes = []
            proposed_hybrid_batch_resilience = []
            no_fallback_hybrid_batch_resilience = []

            # Separate pools per batch to avoid carry-over artifacts
            proposed_pool = QKDResourcePool()
            no_fallback_pool = QKDResourcePool()

            for _ in range(sessions_per_batch):
                # Proposed adaptive fallback hybrid
                proposed_result = simulate_session(
                    hops=CONFIG['baseline_hops'],
                    num_endpoints=CONFIG['baseline_endpoints'],
                    arrival_rate=CONFIG['baseline_arrival_rate'],
                    mode='hybrid',
                    qkd_pool=proposed_pool,
                    force_qkd_success=True if qkd_available else False,
                    force_qkd_failure=False if qkd_available else True,
                )

                # No-fallback hybrid baseline
                no_fallback_result = simulate_session(
                    hops=CONFIG['baseline_hops'],
                    num_endpoints=CONFIG['baseline_endpoints'],
                    arrival_rate=CONFIG['baseline_arrival_rate'],
                    mode='hybrid_no_fallback',
                    fallback=False,
                    qkd_pool=no_fallback_pool,
                    force_qkd_success=True if qkd_available else False,
                    force_qkd_failure=False if qkd_available else True,
                )

                proposed_hybrid_batch_successes.append(1 if proposed_result['success'] else 0)
                no_fallback_hybrid_batch_successes.append(1 if no_fallback_result['success'] else 0)

                proposed_hybrid_batch_resilience.append(proposed_result['effective_security_resilience'])
                no_fallback_hybrid_batch_resilience.append(no_fallback_result['effective_security_resilience'])

            proposed_hybrid_success_rate = np.mean(proposed_hybrid_batch_successes) * 100.0
            no_fallback_hybrid_success_rate = np.mean(no_fallback_hybrid_batch_successes) * 100.0

            proposed_hybrid_resilience = np.mean(proposed_hybrid_batch_resilience)
            no_fallback_hybrid_resilience = np.mean(no_fallback_hybrid_batch_resilience)

            proposed_hybrid_success_rates.append(proposed_hybrid_success_rate)
            no_fallback_hybrid_success_rates.append(no_fallback_hybrid_success_rate)

            proposed_hybrid_resilience_scores.append(proposed_hybrid_resilience)
            no_fallback_hybrid_resilience_scores.append(no_fallback_hybrid_resilience)

            writer.writerow([
                b,
                1 if qkd_available else 0,
                proposed_hybrid_success_rate,
                no_fallback_hybrid_success_rate,
                proposed_hybrid_resilience,
                no_fallback_hybrid_resilience
            ])

    # -----------------------------
    # Plot raw simulation outputs directly
    # -----------------------------
    proposed_hybrid_success_plot = np.array(proposed_hybrid_success_rates)
    no_fallback_hybrid_success_plot = np.array(no_fallback_hybrid_success_rates)

    proposed_hybrid_resilience_plot = np.array(proposed_hybrid_resilience_scores)
    no_fallback_hybrid_resilience_plot = np.array(no_fallback_hybrid_resilience_scores)

    # -----------------------------
    # Plot
    # -----------------------------
    fig, ax1 = plt.subplots(figsize=(13, 7))
    ax2 = ax1.twinx()

    # Outage shaded window
    ax1.axvspan(outage_start - 0.5, outage_end + 0.5, alpha=0.15, color='gray')

    # Left axis: session success %
    ax1.plot(
        x, proposed_hybrid_success_plot,
        marker='o', linewidth=2.8, markersize=8,
        color='tab:blue',
        label='Proposed Hybrid: Session Success Rate'
    )
    ax1.plot(
        x, no_fallback_hybrid_success_plot,
        marker='s', linewidth=2.8, markersize=8,
        color='tab:green',
        label='No-Fallback Hybrid: Session Success Rate'
    )

    # Right axis: resilience
    ax2.plot(
        x, proposed_hybrid_resilience_plot,
        marker='^', linestyle='--', linewidth=2.8, markersize=8,
        color='red',
        label='Proposed Hybrid: Security Resilience'
    )
    ax2.plot(
        x, no_fallback_hybrid_resilience_plot,
        marker='d', linestyle='--', linewidth=2.8, markersize=8,
        color='tab:orange',
        label='No-Fallback Hybrid: Security Resilience'
    )

    ax1.set_xlabel('Session Batch Index')
    ax1.set_ylabel('Session Success Rate (%)')
    ax2.set_ylabel('Security Resilience Index')
    ax1.set_ylim(0, 105)
    ax2.set_ylim(0, 1.05)
    ax1.grid(True, alpha=0.3)

    # Outage label
    ax1.text(
        (outage_start + outage_end) / 2,
        8,
        'QKD outage window',
        ha='center',
        va='bottom',
        fontsize=12
    )

    # Annotation 1: continuity preserved
    ax1.annotate(
        'Continuity preserved',
        xy=(10, proposed_hybrid_success_plot[10]),
        xytext=(14.5, 90),
        fontsize=12,
        arrowprops=dict(arrowstyle='->', lw=1.6)
    )

    # Annotation 2: resilience maintained
    ax2.annotate(
        '   Hybrid key composition\npreserves strong resilience',
        xy=(10, proposed_hybrid_resilience_plot[10]),
        xytext=(14.5, 0.70),
        fontsize=12,
        arrowprops=dict(arrowstyle='->', lw=1.6)
    )

    # Annotation 3: no-fallback degradation
    ax1.annotate(
        '   No-Fallback Hybrid\ndegrades under outage',
        xy=(10, no_fallback_hybrid_success_plot[10]),
        xytext=(1.5, 32),
        fontsize=12,
        arrowprops=dict(arrowstyle='->', lw=1.6)
    )

    # Combined legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='lower left', fontsize=11)

    plt.tight_layout()
    plt.savefig(
        os.path.join(RESULTS_PLOTS, 'exp7_adaptive_fallback_timeline.png'),
        dpi=300
    )
    plt.close()