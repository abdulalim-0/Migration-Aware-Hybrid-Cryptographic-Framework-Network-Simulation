import csv
import os
from config import RESULTS_RAW, CONFIG
from core.plotting import save_bar
from models.protocol_model import simulate_session
from models.qkd_model import QKDResourcePool


def run_exp5():
    comps = {
        'Classical Handshake': [],
        'PQC Handshake': [],
        'QKD Retrieval': [],
        'Key Combiner / KDF': [],
    }

    pool = QKDResourcePool()

    for _ in range(CONFIG['sessions_per_setting']):
        r = simulate_session(mode='hybrid', qkd_pool=pool)
        comps['Classical Handshake'].append(r['classical_ms'])
        comps['PQC Handshake'].append(r['pqc_ms'])
        comps['QKD Retrieval'].append(r['qkd_ms'] + r['qkd_wait_ms'])
        comps['Key Combiner / KDF'].append(r['kdf_ms'])

    labels = list(comps.keys())
    values = [sum(v) / len(v) for v in comps.values()]

    csv_path = os.path.join(RESULTS_RAW, 'exp5_overhead_breakdown.csv')
    with open(csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['component', 'mean_ms'])
        for l, v in zip(labels, values):
            writer.writerow([l, v])

    save_bar(
        labels,
        values,
        'Protocol Component',
        'Mean Session Setup Delay (ms)',
        'exp5_overhead_breakdown.png'
    )