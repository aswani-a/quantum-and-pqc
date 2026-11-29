# Quantum Algorithms Lab (Qiskit)

![CI Status](https://github.com)

Hands-on Qiskit implementations of foundational quantum computing and quantum cryptanalysis algorithms—built as the theoretical companion to [pqc-gated-ai-net](https://github.com).

## Implemented Algorithms
1. **Bell States & Entanglement (`src/foundations/bell_state.py`):** Demonstrates superposition and multi-qubit entanglement.
2. **Grover's Search (`src/search/grovers_search.py`):** Amplitude amplification achieving $O(\sqrt{N})$ search speedup (motivating AES-256 over AES-128).
3. **Shor's Period-Finding (`src/cryptanalysis/shors_period_finding.py`):** Inverse QFT period extraction factoring $N=15$ into $3 \times 5$ (demonstrating why RSA/ECC are vulnerable to quantum adversaries).

## Quickstart
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

PYTHONPATH=. python3 src/cryptanalysis/shors_period_finding.py
PYTHONPATH=. python3 -m unittest discover -s tests -v
```
