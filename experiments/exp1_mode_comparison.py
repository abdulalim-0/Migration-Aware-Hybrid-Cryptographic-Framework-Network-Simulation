import csv
import os
from config import CONFIG, RESULTS_RAW
from core.metrics import summarize
from core.plotting import save_bar
from models.protocol_model import simulate_session
from models.qkd_model import QKDResourcePool


DISPLAY_NAMES = {
    'classical': 'Classical',
    'pqc': 'PQC',
    'qkd': 'QKD',
    'hybrid': 'Proposed Hybrid',
    'naive_hybrid': 'Naive Hybrid',
}


def run_exp1():
    modes = CONFIG['paper_modes']
    labels, means, errs = [], [], []

    csv_path = os.path.join(RESULTS_RAW, 'exp1_mode_comparison.csv')
    with open(csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['mode', 'mean_latency_ms', 'std', 'ci95', 'success_rate'])

        for mode in modes:
            vals = []
            successes = 0
            pool = QKDResourcePool()
            for _ in range(CONFIG['num_runs']):
                r = simulate_session(
                    hops=CONFIG['baseline_hops'],
                    num_endpoints=CONFIG['baseline_endpoints'],
                    arrival_rate=CONFIG['baseline_arrival_rate'],
                    mode=mode,
                    qkd_pool=pool,
                )
                if r['success']:
                    vals.append(r['latency_ms'])
                    successes += 1

            s = summarize(vals)
            labels.append(DISPLAY_NAMES.get(mode, mode))
            means.append(s['mean'])
            errs.append(s['ci95'])
            writer.writerow([mode, s['mean'], s['std'], s['ci95'], successes / CONFIG['num_runs']])

    save_bar(
        labels,
        means,
        'Cryptographic Scheme',
        'Session Establishment Latency (ms)',
        'exp1_mode_comparison_latency.png',
        errs
    )