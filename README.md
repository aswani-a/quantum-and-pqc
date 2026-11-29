# Quantum Algorithms Lab (Qiskit)

![CI Status](https://github.com)

Hands-on Qiskit implementations of foundational quantum computing, oracle query, and quantum cryptanalysis algorithms—built as the theoretical companion to [pqc-gated-ai-net](https://github.com).

## Implemented Algorithms
1. **Bell States & Entanglement (`src/foundations/bell_state.py`):** Superposition and multi-qubit entanglement.
2. **Quantum Teleportation (`src/foundations/quantum_teleportation.py`):** State transfer using pre-shared Bell pairs.
3. **Deutsch–Jozsa Algorithm (`src/foundations/deutsch_jozsa.py`):** Distinguishes constant vs. balanced functions in 1 oracle query.
4. **Bernstein–Vazirani Algorithm (`src/search/bernstein_vazirani.py`):** Recovers an $n$-bit hidden secret string in 1 query.
5. **Grover's Search (`src/search/grovers_search.py`):** Amplitude amplification achieving $O(\sqrt{N})$ search speedup.
6. **Shor's Period-Finding (`src/cryptanalysis/shors_period_finding.py`):** Inverse QFT period extraction factoring $N=15$ into $3 \times 5$.
7. **BB84 Quantum Key Distribution (`src/cryptanalysis/bb84_qkd.py`):** Quantum key exchange with eavesdropper (QBER) detection.

## Quickstart
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

PYTHONPATH=. python3 src/search/bernstein_vazirani.py
PYTHONPATH=. python3 -m unittest discover -s tests -v
```
