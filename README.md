# Quantum & Post-Quantum Algorithms Lab (Qiskit + Rust)

![CI Status](https://github.com)

Implementations of foundational quantum algorithms in **Python (Qiskit)** alongside native **Rust** implementations of all three NIST Post-Quantum Cryptography standards (FIPS 203, 204, and 205).

## Part 1: Quantum Computing & Cryptanalysis (`src/` — Qiskit)
1. **Bell States & Entanglement (`src/foundations/bell_state.py`)**
2. **Quantum Teleportation (`src/foundations/quantum_teleportation.py`)**
3. **Deutsch–Jozsa Algorithm (`src/foundations/deutsch_jozsa.py`)**
4. **Bernstein–Vazirani Algorithm (`src/search/bernstein_vazirani.py`)**
5. **Grover's Search (`src/search/grovers_search.py`)**
6. **Shor's Period-Finding (`src/cryptanalysis/shors_period_finding.py`)**
7. **BB84 Quantum Key Distribution (`src/cryptanalysis/bb84_qkd.py`)**

## Part 2: Post-Quantum Cryptography (`rust_pqc/` — Rust)
- **FIPS 203 (`ML-KEM-768`):** Module-Lattice Key Encapsulation Mechanism
- **FIPS 204 (`ML-DSA-65`):** Module-Lattice Digital Signature Algorithm
- **FIPS 205 (`SLH-DSA-SHA2-128f`):** Stateless Hash-Based Digital Signatures

## Quickstart
```bash
# Run Qiskit quantum tests
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=. python3 -m unittest discover -s tests -v

# Run native Rust PQC suite & benchmarks
cd rust_pqc && cargo run --release && cargo test --release
```
