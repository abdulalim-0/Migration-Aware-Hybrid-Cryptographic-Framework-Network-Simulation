# A Migration-Aware Hybrid Cryptographic Framework With Adaptive Fallback— Simulation Code


> **Simulation source code for the paper:**
>
> *"A Migration-Aware Hybrid Cryptographic Framework With Adaptive Fallback for Classical, Post-Quantum, and Quantum Key Distribution Security"*


---

## Overview

This repository contains the complete Python-based, **network-aware discrete-event simulation** used to produce all performance evaluation results (Section VI, Figures 4–11) of the paper.

The simulator models **secure end-to-end session establishment** across a multi-hop heterogeneous network where classical cryptography (e.g., ECDHE), post-quantum cryptography (e.g., Kyber-768), and quantum key distribution (QKD) coexist. It operates at the **architecture level** — capturing realistic timing behavior, QKD resource constraints, and failure modes derived from published hardware benchmarks — rather than re-implementing actual cryptographic primitives.

The central research question addressed by the simulation:

> *Can a migration-aware hybrid framework deliver 100% session continuity, bounded latency, and robust resilience via endpoint-local key composition and adaptive fallback, within multi-hop networks of partially trusted nodes and partially or temporarily unavailable QKD infrastructure?*

The answer is validated through **eight controlled experiments** across five cryptographic baseline schemes, with **120 independent runs × 300 sessions** per configuration.

---

## Table of Contents

- [Key Contributions](#key-contributions)
- [Framework Architecture](#framework-architecture)
- [Research Questions & Experiments](#research-questions--experiments)
- [Project Structure](#project-structure)
- [Simulation Models](#simulation-models)
- [Cryptographic Modes](#cryptographic-modes)
- [Key Simulation Parameters](#key-simulation-parameters)
- [Installation](#installation)
- [Contributing](#contributing)
- [Usage](#usage)
  - [Run All Experiments](#run-all-experiments)
  - [Run Individual Experiments](#run-individual-experiments)
- [Results](#results)
  - [Experiment 1: Baseline Latency Comparison](#experiment-1-baseline-latency-comparison)
  - [Experiment 5: Overhead Breakdown](#experiment-5-overhead-breakdown)
  - [Experiment 6: Migration-Aware Performance](#experiment-6-migration-aware-performance)
  - [Experiment 8: Security Resilience Under Partial Compromise](#experiment-8-security-resilience-under-partial-compromise)
- [Output Files](#output-files)
- [Reproducibility](#reproducibility)
- [Design Decisions & Validity](#design-decisions--validity)
- [Citation](#citation)
- [License](#license)
- [Acknowledgements](#acknowledgements)

---

## Key Contributions

This simulation code directly validates the following technical contributions of the paper:

1. **Migration-aware hybrid framework** — integrates Classical (ECDHE), PQC (Kyber-768), and QKD within a single unified session establishment architecture.
2. **Endpoint-local robust hybrid key composition** — implements Algorithm 1 from the paper:
   ```
   KS_i = KDF(KC_i ∥ KP_i ∥ [KQ_i] ∥ ctx_i)
   ```
   The session key remains secure as long as **at least one** source is uncompromised.
3. **Adaptive fallback mechanism** — when QKD entropy is unavailable, the system automatically continues with Classical + PQC only, maintaining 100% session success.
4. **Three-mode migration model** — Mode 0 (Classical+PQC), Mode 1 (Intermittent QKD), Mode 2 (Full QKD) — supporting phased deployment without infrastructure replacement.
5. **Security resilience evaluation** — NSRI ≥ 0.93 under all single- and dual-source cryptographic compromise scenarios.

---

## Framework Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Endpoint A / B                           │
│  ┌──────────────────── Hybrid Key Management Layer ──────────┐  │
│  │  Classical KA     PQC KEM          QKD Interface          │  │
│  │  (ECDHE)→KC_i    (Kyber-768)→KP_i  (BB84/E91)→KQ_i        │  │
│  │                                    [QKD Avail. Monitor]   │  │
│  │                        ↓                                  │  │
│  │  Key_Buffer = KC_i ∥ KP_i ∥ [ KQ_i if available ]         │  │
│  │                        ↓                                  │  │
│  │       KS_i = KDF(Key_Buffer ∥ ctx_i)   ← Endpoint-local   │  │
│  └───────────────────────────────────────────────────────────┘  │
│                    Secure erasure of KC_i, KP_i, KQ_i           │
│  ┌──────────────────── Secure Channel Layer ──────────────────┐ │
│  │           AEAD-Encrypted Application Data                  │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘

```

**Three operational modes:**

| Mode | Cryptographic Sources | When Used |
|------|-----------------------|-----------|
| **Mode 0** | Classical + PQC only | Initial deployment / QKD absent |
| **Mode 1** | Classical + PQC + QKD (intermittent) | Partial QKD infrastructure |
| **Mode 2** | Classical + PQC + QKD (full) | Complete QKD deployment |

---

## Research Questions & Experiments

| # | Research Question | Experiment | Key Result |
|---|-------------------|------------|------------|
| RQ1 | What is the latency overhead vs. baselines? | Exp 1 | Proposed hybrid: **29.01 ms, 100% success**; But naive hybrid: **32.84 ms**. |
|  | What drives the hybrid overhead? | Exp 5 | KDF = **0.30 ms**; PQC KEM = 7.91 ms (primary driver). |
| RQ2 | How does the framework scale with network size? | Exp 2 | Linear growth: only **+3.62 ms** from 20→100 endpoints. |
|  | How does multi-hop path length affect latency? | Exp 3 | Path-independent overhead: only **+1.86 ms** from 1→5 hops. |
| RQ3 | How efficiently is QKD entropy utilized? | Exp 4 | **10.4% lower** QKD entropy consumption vs. naïve hybrid. |
| RQ4 | Does the framework support incremental migration? | Exp 6 | **100% session success** at 0%, 40%, and 85% QKD availability. |
| RQ5 | Does adaptive fallback preserve continuity under QKD outage? | Exp 7 | **100% continuity** during outage; no-fallback configuration = **0% success**. |
| RQ6 | Is the hybrid composition robust under partial compromise? | Exp 8 | **NSRI ≥ 0.93** under all single- and dual-source compromise scenarios. |

---

## Project Structure

```
.
├── main.py                        # Entry point — runs all 8 experiments sequentially
├── config.py                      # All simulation parameters
├── requirements.txt               # Python dependencies
│
├── models/                        # Core simulation building blocks
│   ├── network_model.py           # Watts–Strogatz topology, shortest-path routing, QKD path availability, relay exposure scoring  
│   ├── crypto_model.py            # Stochastic delays for classical, PQC, KDF operations
│   ├── qkd_model.py               # QKD resource pool: generation, replenishment, acquisition
│   ├── traffic_model.py           # M/M/1 queue model for session arrival and service
│   └── protocol_model.py          # Master session simulator combining all sub-models
│
├── experiments/                   # One file per experiment (Exp 1–8)
│   ├── exp1_mode_comparison.py    # Fig. 4 — Baseline latency across 5 cryptographic schemes
│   ├── exp2_scalability.py        # Fig. 5 — Network size scaling (20–100 endpoints)
│   ├── exp3_hop_impact.py         # Fig. 6 — Hop count impact (1–5 hops)
│   ├── exp4_qkd_utilization.py    # Fig. 7 — QKD entropy generation vs. consumption
│   ├── exp5_overhead_breakdown.py # Fig. 8 — Per-component latency decomposition
│   ├── exp6_migration_aware.py    # Fig. 9 — Migration-phase performance
│   ├── exp7_adaptive_fallback.py  # Fig. 10 — QKD outage and adaptive fallback behavior
│   └── exp8_partial_compromise.py # Fig. 11 — NSRI under partial cryptographic compromise
│
├── core/                          # Shared utilities
│   ├── metrics.py                 # Mean, standard deviation, 95% CI computation
│   ├── plotting.py                # Matplotlib-based figure generation helpers
│   └── utils.py                   # Seed management, reproducibility helpers
│
└── results/
    ├── raw/                       # CSV files — one per experiment (pre-computed)
    └── plots/                     # PNG figures matching paper Figs. 4–11 (pre-computed)
```

---

## Simulation Models

| Model | File | What It Does |
|-------|------|---------------|
| Network | `models/network_model.py` | Watts–Strogatz topology (`k=4`, `p=0.25`), shortest-path routing, per-hop delay (0.8–1.6 ms), QKD path availability (`0.82^hops`) |
| Cryptographic delays | `models/crypto_model.py` | Per-operation latency sampled from `random.uniform()` (e.g., PQC KEM: 6–10 ms, KDF: 0.1–0.5 ms) — see `config.py` for all ranges |
| QKD resource pool | `models/qkd_model.py` | Finite entropy pool (60,000-bit capacity, 96 kbps generation) with acquisition/replenishment logic; triggers fallback when depleted |
| Traffic | `models/traffic_model.py` | M/M/1 queuing delay, capped at 60 ms |
| Protocol (master) | `models/protocol_model.py` | `simulate_session()` — combines all of the above into one session attempt; used by Exp 1, 2, 3, 5, 6, 7 |

---

## Cryptographic Modes

The simulator supports the following operational modes, corresponding to the baseline schemes and proposed framework described in the paper:

| Mode | Classical | PQC | QKD | Adaptive Fallback | Paper Role |
|------|:---------:|:---:|:---:|:-----------------:|------------|
| `classical` | ✓ | — | — | — | Legacy baseline |
| `pqc` | — | ✓ | — | — | PQC migration baseline |
| `qkd` | — | — | ✓ | ✗ (fails if QKD unavailable) | QKD-only baseline |
| `naive_hybrid` | ✓ | ✓ | ✓ | ✗ (extra overhead) | Naïve hybrid baseline |
| `hybrid_no_fallback` | ✓ | ✓ | ✓ | ✗ (fails if QKD unavailable) | No-fallback comparison (Exp 7) |
| `hybrid_no_qkd` | ✓ | ✓ | — | — | Mode 0 / migration baseline (Exp 6) |
| `hybrid` | ✓ | ✓ | ✓ (optional) | ✓ → Classical+PQC | **Proposed framework** |

**Normalized Security Resilience Index (NSRI)** values by mode and QKD state:

| Configuration | NSRI |
|---------------|------|
| Classical only | 0.72 |
| PQC only | 0.93 |
| QKD only (QKD available) | 0.97 |
| QKD only (QKD unavailable) | 0.00 |
| **Proposed Hybrid (all three active, no compromise)** | **0.99** |
| Proposed Hybrid (fallback: Classical+PQC, QKD not used) | 0.95 |
| Naïve Hybrid (all three active, no compromise) | 0.97 |

NSRI is a comparative architectural robustness indicator, not a formal cryptographic proof. It reflects the security coverage provided by the active combination of cryptographic sources under the defined threat model. These values are calibrated design constants consistent with the qualitative security ordering QKD > PQC > Classical (see comments in `experiments/exp8_partial_compromise.py`), not derived security bounds. NSRI under partial-compromise scenarios (single- and dual-source failures) depends on *which specific source* is compromised and is reported separately in [Experiment 8](#experiment-8-security-resilience-under-partial-compromise) below.

---

## Key Simulation Parameters

All parameters are defined in `config.py` as a single `CONFIG` dictionary. Key parameters:

```python
# Reproducibility & statistical reliability
'seed': 42,
'num_runs': 120,              # Independent runs per configuration
'sessions_per_setting': 300,  # Sessions per run

# Network topology (Watts–Strogatz)
'baseline_endpoints': 60,
'endpoints_list': [20, 40, 60, 80, 100],
'avg_degree': 4,
'rewire_prob': 0.25,
'per_hop_delay_ms': (0.8, 1.6),
'qkd_link_coverage': 0.82,    # Per-link QKD channel availability
'relay_compromise_prob': 0.08, # Per-hop relay compromise probability
'baseline_hops': 3,
'hop_counts': [1, 2, 3, 4, 5],

# Cryptographic delays (ms)
'classical_crypto_ms': (0.8, 1.5),
'pqc_delay_ms': (6.0, 10.0),
'kdf_delay_ms': (0.1, 0.5),
'classical_rounds': 2,         # Authenticated control-plane round-trips
'qkd_control_rounds': 3,       # QKD coordination round-trips
'naive_extra_rounds': 2,       # Extra rounds in naïve hybrid

# QKD resource pool
'qkd_generation_rate_kbps': 96.0,
'qkd_pool_capacity_bits': 60000,
'qkd_key_bits_per_session': 1024,
'qkd_availability': 0.85,
'qkd_max_wait_ms': 18.0,
'qkd_initial_fill_ratio': 0.65,

# Traffic (M/M/1 queue)
'service_rate': 18.0,           # Sessions/s
'baseline_arrival_rate': 6,     # Sessions/s (baseline)
'arrival_rates': [4, 6, 8, 10, 12, 14, 16, 18, 20],
```

To modify parameters, edit `config.py` directly. All experiments read parameters from `CONFIG` at runtime.

---

## Installation

### Clone the Repository

```bash
git clone https://github.com/meetabdulalim/Migration-Aware-Hybrid-Cryptographic-Framework-Network-Simulation.git
cd Migration-Aware-Hybrid-Cryptographic-Framework-Network-Simulation
```

### Requirements

- Python **3.9 or higher**
- pip

### Install Dependencies

```bash
pip install -r requirements.txt
```

Or install packages individually:

```bash
pip install numpy pandas matplotlib networkx pyyaml
```

### Verify Installation

```bash
python -c "import numpy, pandas, matplotlib, networkx; print('All dependencies installed.')"
```

---

## Contributing

Contributions, forks, and pull requests are welcome. If you'd like to use, extend, or modify this simulation code, please follow these guidelines:

1. **Fork the repository** and create a new branch for your change (e.g., `feature/new-experiment`, `fix/qkd-pool-bug`).
2. **Keep reproducibility intact** — do not change the default `seed=42` or the statistical setup (120 runs × 300 sessions) in `config.py` unless your PR is specifically about extending the experimental design. If you do change it, clearly document the new configuration and update `results/raw/` and `results/plots/` accordingly.
3. **Match the existing code structure** — new experiments go under `experiments/`, new shared logic under `core/`, and new simulation building blocks under `models/`. Keep one file per experiment, following the `expN_*.py` naming convention.
4. **Test before submitting** — run `python main.py` (or the specific experiment you touched) and confirm it completes without errors and produces sensible CSV/plot outputs.
5. **Document your changes** — update this README (Project Structure, Output Files, etc.) if you add new files, parameters, or experiments.
6. **Describe your PR clearly** — explain what changed, why, and which paper claim or research question it relates to (if any).
7. **Cite the paper** if your fork or derivative work builds on this framework (see [Citation](#citation)).

For bug reports or feature requests, please open an Issue describing the problem, steps to reproduce (if applicable), and your environment (Python version, OS).

---

## Usage

### Run All Experiments

```bash
python main.py
```

This runs all 8 experiments sequentially and saves outputs to:
- `results/raw/` — CSV files with all numerical results
- `results/plots/` — PNG figures corresponding to Figs. 4–11 in the paper


### Run Individual Experiments

Each experiment can be run independently:

```bash
# Experiment 1 — Baseline latency comparison (Fig. 4)
python -c "from experiments.exp1_mode_comparison import run_exp1; run_exp1()"

# Experiment 2 — Scalability under increasing network size (Fig. 5)
python -c "from experiments.exp2_scalability import run_exp2; run_exp2()"

# Experiment 3 — Multi-hop impact (Fig. 6)
python -c "from experiments.exp3_hop_impact import run_exp3; run_exp3()"

# Experiment 4 — QKD entropy utilization (Fig. 7)
python -c "from experiments.exp4_qkd_utilization import run_exp4; run_exp4()"

# Experiment 5 — Overhead breakdown (Fig. 8)
python -c "from experiments.exp5_overhead_breakdown import run_exp5; run_exp5()"

# Experiment 6 — Migration-aware performance (Fig. 9)
python -c "from experiments.exp6_migration_aware import run_exp6; run_exp6()"

# Experiment 7 — Adaptive fallback under QKD outage (Fig. 10)
python -c "from experiments.exp7_adaptive_fallback import run_exp7; run_exp7()"

# Experiment 8 — NSRI under partial compromise (Fig. 11)
python -c "from experiments.exp8_partial_compromise import run_exp8; run_exp8()"
```

Alternatively, comment out unwanted experiments in `main.py` and run `python main.py`.

---

## Results

Pre-computed results from the paper run are included in `results/raw/` and `results/plots/`. Running `main.py` will overwrite them with freshly computed results. Due to the fixed seed (`seed=42`), all numerical results are fully reproducible and should match the paper exactly.

### Experiment 1: Baseline Latency Comparison

*Session establishment latency across five cryptographic schemes at the baseline configuration. Source: `results/raw/exp1_mode_comparison.csv`*

| Scheme | Mean Latency (ms) | 95% CI | Session Success Rate |
|--------|:-----------------:|:------:|:--------------------:|
| Classical | 17.28 | ±0.17 | 100% |
| PQC | 18.73 | ±0.20 | 100% |
| QKD-only | 19.55 | ±0.40 | **41.7%** |
| **Proposed Hybrid** | **29.01** | **±0.85** | **100%** |
| Naïve Hybrid | 32.84 | ±1.28 | 100% |

The proposed hybrid incurs ~10.3 ms additional overhead over PQC-only, while completely eliminating the 58.3% session failure rate of QKD-only operation.

### Experiment 5: Overhead Breakdown

*Per-component mean contribution to proposed hybrid session latency. Source: `results/raw/exp5_overhead_breakdown.csv`*

| Protocol Component | Mean Latency (ms) |
|--------------------|:-----------------:|
| Classical Handshake (ECDHE + control) | 6.67 |
| PQC Handshake (Kyber-768 KEM) | **7.91** |
| QKD Entropy Retrieval | 3.68 |
| Hybrid KDF (HKDF-SHA256) | **0.30** |

The KDF/combiner logic contributes only 0.30 ms. The overhead originates from the individual key establishment protocols, not the hybrid composition itself.

### Experiment 6: Migration-Aware Performance

*Session success rate and NSRI across three deployment phases. Source: `results/raw/exp6_migration_aware.csv`*

| Deployment Phase | Session Success Rate | NSRI |
|-----------------|:--------------------:|:----:|
| Baseline Hybrid (Classical+PQC) | 100% | 0.950 |
| Partial/Intermittent QKD | 100% | 0.959 |
| QKD-Enhanced Hybrid | 100% | 0.967 |

100% session continuity is maintained across all migration phases. Security resilience increases progressively as QKD infrastructure expands.

### Experiment 8: Security Resilience Under Partial Compromise

*NSRI under eight compromise scenarios. Source: `results/raw/exp8_partial_compromise.csv`*

| Scenario | Proposed Hybrid NSRI | Naïve Hybrid NSRI |
|----------|:--------------------:|:-----------------:|
| No compromise | 0.9900 | 0.97 |
| Classical broken | 0.9702 | 0.73 |
| PQC broken | 0.9702 | 0.74 |
| QKD unavailable | 0.9702 | 0.74 |
| Classical + PQC broken | 0.9603 | 0.32 |
| Classical + QKD unavailable | 0.9504 | 0.31 |
| PQC + QKD unavailable | 0.9306 | 0.30 |
| All three broken | 0.00 | 0.00 |

The proposed hybrid maintains **NSRI ≥ 0.93** under all single- and dual-source compromise scenarios — the floor predicted by the paper's security argument. The naïve hybrid degrades to NSRI 0.30–0.32 under dual-source scenarios.

---

## Output Files

After running `main.py`, the following files are generated:

| File | Content | Paper Figure |
|------|---------|:------------:|
| `results/raw/exp1_mode_comparison.csv` | Mean latency, CI, success rate per mode | Fig. 4 |
| `results/raw/exp2_scalability.csv` | Latency vs. endpoint count per mode | Fig. 5 |
| `results/raw/exp3_hop_impact.csv` | Latency vs. hop count per mode | Fig. 6 |
| `results/raw/exp4_qkd_utilization.csv` | QKD entropy generated vs. consumed | Fig. 7 |
| `results/raw/exp5_overhead_breakdown.csv` | Per-component mean delay | Fig. 8 |
| `results/raw/exp6_migration_aware.csv` | Success rate and NSRI per migration phase | Fig. 9 |
| `results/raw/exp7_adaptive_fallback_timeline.csv` | Per-batch success rate and NSRI during outage | Fig. 10 |
| `results/raw/exp8_partial_compromise.csv` | NSRI per scheme per compromise scenario | Fig. 11 |
| `results/plots/exp1_mode_comparison_latency.png` | Bar chart — baseline latency | Fig. 4 |
| `results/plots/exp2_scalability_all_schemes.png` | Line chart — latency vs. endpoints | Fig. 5 |
| `results/plots/exp3_hop_impact_all_schemes.png` | Line chart — latency vs. hops | Fig. 6 |
| `results/plots/exp4_qkd_utilization.png` | Line chart — QKD entropy | Fig. 7 |
| `results/plots/exp5_overhead_breakdown.png` | Bar chart — component breakdown | Fig. 8 |
| `results/plots/exp6_migration_aware.png` | Grouped bar — migration phases | Fig. 9 |
| `results/plots/exp7_adaptive_fallback_timeline.png` | Timeline — fallback behavior | Fig. 10 |
| `results/plots/exp8_partial_compromise.png` | Grouped bar — NSRI under compromise | Fig. 11 |

---

## Reproducibility

All results in the paper are fully reproducible. The simulation uses a global random seed (`seed=42` in `config.py`), set at startup via:

```python
from core.utils import set_seed
set_seed(CONFIG['seed'])
```

Running `python main.py` with the default configuration will produce numerical results identical to those reported in the paper's Section VI and the pre-computed files in `results/raw/`.

**Statistical setup:**
- 120 independent runs per configuration
- 300 sessions per run
- 95% confidence intervals: `CI = 1.96 × σ / √n`
- All figures generated directly from CSV files

---

## Design Decisions & Validity

### Why stochastic delays rather than a hardware testbed?

This simulation targets **architecture-level evaluation**, not implementation benchmarking. The goal is to compare the structural behavior of five cryptographic composition strategies under realistic network and resource conditions — not to measure the performance of a specific cryptographic library or QKD vendor.

Stochastic delay ranges are derived from published benchmarks for Kyber-768, ECDHE, and HKDF. This approach:
1. Isolates architectural differences from implementation-specific optimizations
2. Produces statistically robust comparisons via 120 independent runs
3. Avoids platform-specific or vendor-specific bias
4. Enables systematic parameter sweeps not feasible on hardware testbeds

Experimental validation using physical QKD testbeds and hardware-implemented PQC primitives is identified as an important direction for future work.

### Connection to paper claims

Every numerical claim in Section VI (Performance Evaluation) of the paper traces directly to a specific CSV file in `results/raw/`. The figures in `results/plots/` correspond exactly to Figures 4–11 in the paper.

---

## Citation

If you use this simulation code or build upon the proposed framework in your research, please cite:

<!-- ```bibtex
@article{alim2025migration,
  title   = {A Migration-Aware Hybrid Cryptographic Framework With Adaptive
             Fallback for Classical, Post-Quantum, and Quantum Key
             Distribution Security},
  author  = {[Author Name(s)]},
  journal = {IEEE Transactions on Quantum Engineering},
  year    = {2025},
  doi     = {10.1109/TQE.2025.XXXXXXX}
}
``` -->

---

## License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for details.

---

## Acknowledgements

Network topology generation uses the [NetworkX](https://networkx.org/) library.
Statistical analysis and numerical computation use [NumPy](https://numpy.org/) and [Pandas](https://pandas.pydata.org/).
Figures are generated with [Matplotlib](https://matplotlib.org/).
