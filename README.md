# Quantum & Post-Quantum Algorithms Lab (Qiskit + Rust PyO3)

[![Unified Qiskit + Rust PyO3 CI](https://github.com)](https://github.com)
[![License: MIT](https://shields.io)](LICENSE)

A unified research repository combining **Qiskit 2.x** quantum computing and cryptanalysis circuits with native **Rust** implementations of NIST Post-Quantum Cryptography standards (**FIPS 203 ML-KEM-768** and **FIPS 204 ML-DSA-65**) exposed to Python via **PyO3 + maturin**.

---

## 1. Implemented Quantum & PQC Modules

### Quantum Computing & Cryptanalysis (`src/` — Qiskit 2.x)
* **Bell States & Entanglement (`src/foundations/bell_state.py`):** Superposition and maximally entangled $\lvert\Phi^+\rangle$ state preparation.
* **Quantum Teleportation (`src/foundations/quantum_teleportation.py`):** Quantum state transfer using pre-shared Bell pairs and coherent corrections.
* **Deutsch–Jozsa Algorithm (`src/foundations/deutsch_jozsa.py`):** Distinguishes constant vs. balanced boolean functions in a single oracle query.
* **Bernstein–Vazirani Algorithm (`src/search/bernstein_vazirani.py`):** Recovers an $n$-bit hidden secret string $s$ in 1 query.
* **Grover's Search (`src/search/grovers_search.py`):** Amplitude amplification achieving $O(\sqrt{N})$ quadratic speedup (motivating AES-256 over AES-128).
* **Shor's Period-Finding (`src/cryptanalysis/shors_period_finding.py`):** Modular exponentiation $a^x \bmod 15$ for all coprime bases $a \in \{2,4,7,8,11,13\}$ with Inverse `QFTGate` and continued-fraction factor recovery.
* **BB84 Quantum Key Distribution (`src/cryptanalysis/bb84_qkd.py`):** Quantum key exchange simulation with Quantum Bit Error Rate (QBER) eavesdropper detection.

![Shor Quantum Circuit](results/shor_circuit.png)

### Native Rust Post-Quantum Cryptography (`rust_pqc/` — FIPS 203 & FIPS 204)
* **ML-KEM-768 (FIPS 203):** Module-lattice key encapsulation mechanism (`1,184 B` encapsulation key, `1,088 B` ciphertext, `32 B` shared secret) with implicit rejection tests.
* **ML-DSA-65 (FIPS 204):** Module-lattice digital signatures (`1,952 B` public key, `3,309 B` signature) validated with deterministic Known-Answer Test (KAT) vectors.
* **PyO3 Zero-Copy FFI Bindings (`rust_pqc/src/lib.rs`):** Exposes `mlkem_keygen`, `mlkem_encaps`, `mlkem_decaps`, `mldsa_keygen`, `mldsa_sign`, and `mldsa_verify` directly to Python.

---

## 2. 3-Way Performance Benchmark & PyO3 FFI Overhead

To quantify the engineering trade-offs between research prototyping in pure Python and production deployment in compiled Rust, we benchmarked 100 iterations of identical operations across three execution layers (`experiments/three_way_pqc_benchmark.py`):

| Operation | Pure Python (`dilithium-py` / `kyber-py`) | Rust via PyO3 FFI | Pure Native Rust (`bench_native`) | PyO3 FFI Boundary Overhead | Speedup (Python $\rightarrow$ PyO3) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **ML-DSA-65 Sign** | `59.3168 ms` | `1.6238 ms` | `0.3979 ms` | `+1.2258 ms` | **36.5x faster** |
| **ML-DSA-65 Verify** | `10.9928 ms` | `0.2591 ms` | `0.0925 ms` | `+0.1666 ms` | **42.4x faster** |
| **ML-KEM-768 Handshake** | `11.0407 ms` | `0.1661 ms` | `0.1541 ms` | `+0.0120 ms` | **66.5x faster** |

![3-Way PQC Latency Comparison](results/three_way_pqc_latency.png)

**Key Takeaway:** Crossing the Python–Rust FFI boundary adds only **0.012 ms – 1.23 ms** of overhead while delivering a **36x to 66x speedup** over pure Python, keeping end-to-end PQC verification well under **0.3 ms**.

---

## 3. Cross-Platform Build & Quickstart Instructions

### Prerequisites
* **Python 3.10+** (tested on Python 3.12 and 3.14)
* **Rust Toolchain (`cargo` & `rustc`):** Install via [rustup.rs](https://rustup.rs)

### Linux & macOS
```bash
git clone https://github.com
cd quantum-and-pqc

# 1. Create virtual environment & install Python dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt maturin

# 2. Run native Rust unit & NIST KAT vector tests
(cd rust_pqc && cargo test --release)

# 3. Compile and install the Rust PyO3 extension into Python
PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 maturin develop --release --manifest-path rust_pqc/Cargo.toml

# 4. Run unified Qiskit + Rust unit tests and 3-way benchmarks
PYTHONPATH=. python3 -m unittest discover -s tests -v
PYTHONPATH=. python3 experiments/three_way_pqc_benchmark.py
```

### Windows (PowerShell)
```powershell
git clone https://github.com
cd quantum-and-pqc

# 1. Create virtual environment & install Python dependencies
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt maturin

# 2. Run native Rust unit & NIST KAT vector tests
Push-Location rust_pqc; cargo test --release; Pop-Location

# 3. Compile and install the Rust PyO3 extension into Python
\$env:PYO3_USE_ABI3_FORWARD_COMPATIBILITY="1"
maturin develop --release --manifest-path rust_pqc\Cargo.toml

# 4. Run unified Qiskit + Rust unit tests and 3-way benchmarks
\$env:PYTHONPATH="."
python -m unittest discover -s tests -v
python experiments\three_way_pqc_benchmark.py
```
