import csv
import os
from config import RESULTS_RAW, CONFIG
from core.metrics import summarize
from core.plotting import save_grouped_bar
from models.protocol_model import simulate_session
from models.qkd_model import QKDResourcePool


SCENARIOS = [
    ('Baseline Hybrid\n(Classical+PQC)', {'mode': 'hybrid_no_qkd', 'num_endpoints': 60, 'arrival_rate': 8, 'qkd_prob': 0.0}),
    ('Partial / Intermittent\nQKD Availability', {'mode': 'hybrid', 'num_endpoints': 80, 'arrival_rate': 10, 'qkd_prob': 0.40}),
    ('QKD-Enhanced Hybrid\n(Classical+PQC+QKD)', {'mode': 'hybrid', 'num_endpoints': 80, 'arrival_rate': 10, 'qkd_prob': 0.85}),
]


def run_exp6():
    labels = []
    success_means = []
    resilience_means = []

    csv_path = os.path.join(RESULTS_RAW, 'exp6_migration_aware.csv')

    with open(csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['scenario', 'session_success_rate', 'effective_security_resilience'])

        for label, params in SCENARIOS:
            successes = []
            resiliences = []
            pool = QKDResourcePool(availability=params['qkd_prob'])

            for _ in range(CONFIG['sessions_per_setting']):
                r = simulate_session(
                    hops=CONFIG['baseline_hops'],
                    mode=params['mode'],
                    num_endpoints=params['num_endpoints'],
                    arrival_rate=params['arrival_rate'],
                    qkd_prob=params['qkd_prob'],
                    qkd_pool=pool,
                )
                successes.append(1 if r['success'] else 0)
                resiliences.append(r['effective_security_resilience'])

            s_success = summarize(successes)
            s_res = summarize(resiliences)

            labels.append(label)
            success_means.append(s_success['mean'])
            resilience_means.append(s_res['mean'])

            writer.writerow([label, s_success['mean'], s_res['mean']])

    save_grouped_bar(
        labels,
        {
            'Effective Security Resilience': resilience_means,
            'Session Success Rate': success_means,
        },
        'Deployment Scenario',
        'Normalized Score',
        'exp6_migration_aware.png',
    )