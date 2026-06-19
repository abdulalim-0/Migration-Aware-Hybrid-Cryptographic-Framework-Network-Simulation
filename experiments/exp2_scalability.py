import csv
import os
from config import CONFIG, RESULTS_RAW
from core.metrics import summarize
from core.plotting import save_multi_line
from models.protocol_model import simulate_session
from models.qkd_model import QKDResourcePool


DISPLAY_NAMES = {
    'classical': 'Classical',
    'pqc': 'PQC',
    'qkd': 'QKD',
    'hybrid': 'Proposed Hybrid',
    'naive_hybrid': 'Naive Hybrid',
}


def run_exp2():
    csv_path = os.path.join(RESULTS_RAW, 'exp2_scalability.csv')
    series = []

    with open(csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['mode', 'endpoints', 'mean_latency_ms', 'std', 'ci95'])

        for mode in CONFIG['paper_modes']:
            xs, ys, errs = [], [], []
            for n in CONFIG['endpoints_list']:
                vals = []
                pool = QKDResourcePool()
                arrival = min(CONFIG['baseline_arrival_rate'] + n / 40.0, CONFIG['service_rate'] - 1.0)

                for _ in range(CONFIG['sessions_per_setting']):
                    r = simulate_session(
                        hops=CONFIG['baseline_hops'],
                        num_endpoints=n,
                        arrival_rate=arrival,
                        mode=mode,
                        qkd_pool=pool,
                    )
                    if r['success']:
                        vals.append(r['latency_ms'])

                s = summarize(vals)
                xs.append(n)
                ys.append(s['mean'])
                errs.append(s['ci95'])
                writer.writerow([mode, n, s['mean'], s['std'], s['ci95']])

            series.append((DISPLAY_NAMES.get(mode, mode), xs, ys, errs))

    save_multi_line(
        series,
        'Network Size (Number of Endpoints)',
        'Session Establishment Latency (ms)',
        'exp2_scalability_all_schemes.png',
    )