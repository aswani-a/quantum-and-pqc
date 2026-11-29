# Quantum & Post-Quantum Algorithms Lab (Qiskit + Rust PyO3)

![CI Status](https://github.com/aswani-a/quantum-and-pqc/actions/workflows/ci.yml/badge.svg)

A unified laboratory combining **Qiskit** quantum computing/cryptanalysis circuits with native **Rust** NIST Post-Quantum Cryptography (**ML-KEM-768** & **ML-DSA-65**) exposed to Python via **PyO3 + maturin**.

## Implemented Algorithms
### 1. Quantum Computing & Cryptanalysis (`src/` — Qiskit)
- **Bell States & Entanglement** (`src/foundations/bell_state.py`)
- **Quantum Teleportation** (`src/foundations/quantum_teleportation.py`)
- **Deutsch–Jozsa Algorithm** (`src/foundations/deutsch_jozsa.py`)
- **Bernstein–Vazirani Algorithm** (`src/search/bernstein_vazirani.py`)
- **Grover's Search** (`src/search/grovers_search.py`)
- **Shor's Period-Finding** (`src/cryptanalysis/shors_period_finding.py`)
- **BB84 Quantum Key Distribution** (`src/cryptanalysis/bb84_qkd.py`)

### 2. Native Rust Post-Quantum Cryptography (`rust_pqc/` — PyO3 Python Bindings)
- **ML-KEM-768 (FIPS 203)** & **ML-DSA-65 (FIPS 204)** compiled to a native Python extension via `maturin`.
- **Unified Experiment (`experiments/quantum_attack_vs_rust_pqc.py`):** Simulates Shor's factoring attack alongside native Rust PQC defense and 100-iteration FFI benchmarks.

## Quickstart
```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt maturin
(cd rust_pqc && maturin develop --release)

PYTHONPATH=. python3 experiments/quantum_attack_vs_rust_pqc.py
PYTHONPATH=. python3 -m unittest discover -s tests -v
```
