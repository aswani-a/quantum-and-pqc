# Quantum & Post-Quantum Algorithms Lab (Qiskit + Rust PyO3)

[![Unified Qiskit + Rust PyO3 CI](https://github.com/aswani-a/quantum-and-pqc/actions/workflows/ci.yml/badge.svg)](https://github.com/aswani-a/quantum-and-pqc/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An educational and systems-benchmarking repository combining **Qiskit 2.x** quantum circuits with native **Rust** implementations of NIST Post-Quantum Cryptography standards (**FIPS 203 ML-KEM-768**, **FIPS 204 ML-DSA-65**, and **FIPS 205 SLH-DSA-SHA2-128f**) exposed to Python via **PyO3 + maturin**.

---

## 1. Quantum Computing & Cryptanalysis Modules (`src/` — Qiskit 2.x)

* **Bell States (`src/foundations/bell_state.py`):** Prepares $\lvert\Phi^+\rangle$ entanglement and verifies ~50/50 `00`/`11` measurement statistics.
* **Quantum Teleportation (`src/foundations/quantum_teleportation.py`):** Circuit-level state transfer for $\lvert 0\rangle, \lvert 1\rangle, \lvert +\rangle, \lvert -\rangle$ using coherent controlled corrections (deferred measurement principle).
* **Deutsch–Jozsa (`src/foundations/deutsch_jozsa.py`):** Classifies constant vs. balanced boolean oracles in a single query.
* **Bernstein–Vazirani (`src/search/bernstein_vazirani.py`):** Extracts an $n$-bit hidden secret string in one oracle evaluation.
* **Grover's Search (`src/search/grovers_search.py`):** Amplitude amplification across all 2-qubit target states (`00`, `01`, `10`, `11`).
* **Shor's Period-Finding (`src/cryptanalysis/shors_period_finding.py`):** Educational order-finding for $a^x \bmod 15$ across coprime bases $a \in \{2, 4, 7, 8, 11, 13\}$ using Inverse `QFTGate` and continued fractions. *(Educational small-modulus demonstration only; does not break production RSA keys).*
* **BB84 QKD (`src/cryptanalysis/bb84_qkd.py`):** Simulates basis reconciliation and intercept-resend QBER eavesdropper detection. *(Educational quantum circuit simulation; excludes authenticated classical channels, error correction, and privacy amplification).*

![Shor Order-Finding Circuit](results/shor_circuit.png)

---

## 2. Native Rust Post-Quantum Cryptography (`rust_pqc/`)

Exposes Rust implementations of all three NIST PQC standards to Python via **PyO3** (`rust_pqc/src/lib.rs`):

| Standard | Algorithm | Public / Encaps Key | Secret / Decaps Key | Signature / Ciphertext |
| :--- | :--- | :---: | :---: | :---: |
| **NIST FIPS 203** | `ML-KEM-768` | `1,184 B` | `2,400 B` | `1,088 B` (`32 B` shared secret) |
| **NIST FIPS 204** | `ML-DSA-65` | `1,952 B` | `4,032 B` | `3,309 B` |
| **NIST FIPS 205** | `SLH-DSA-SHA2-128f` | `32 B` | `64 B` | `17,088 B` |

* **API Convention:** `mlkem_encaps(ek)` returns `(shared_secret, ciphertext)`.
* **Secret-Key Memory Handling:** Rust secret buffers are wrapped in `ZeroizeOnDrop` so Rust-side copies are wiped upon drop. Once returned as immutable Python `bytes`, lifecycle depends on Python's allocator/GC.
* **Validation Scope:** Rust unit tests verify exact FIPS byte lengths, implicit rejection on tampered ciphertexts, and deterministic seed reproducibility (`ChaCha20Rng`).

---

## 3. 3-Way PQC Latency Benchmark (100 Iterations + 10 Warm-Up)

Benchmarked on **Linux x86_64 (Python 3.14)** comparing pure Python (`dilithium-py` / `kyber-py`), Rust via PyO3 bindings, and the native Rust binary (`rust_pqc/target/release/bench_native`):

| Operation | Pure Python Mean | Rust PyO3 Mean | Rust PyO3 Median | Rust PyO3 P95 | Native Rust Mean |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **ML-DSA-65 Sign** | `63.0878 ms` | `0.6108 ms` | `0.6044 ms` | `0.6391 ms` | `1.4046 ms` |
| **ML-DSA-65 Verify** | `11.4449 ms` | `0.2621 ms` | `0.2600 ms` | `0.2733 ms` | `0.0929 ms` |
| **ML-KEM-768 Handshake** | `11.4872 ms` | `0.1699 ms` | `0.1680 ms` | `0.1764 ms` | `0.1615 ms` |

![3-Way PQC Latency Comparison](results/three_way_pqc_latency.png)

---

## 4. Cross-Platform Quickstart (Linux, macOS & Windows)

### Linux & macOS
```bash
git clone https://github.com/aswani-a/quantum-and-pqc.git
cd quantum-and-pqc

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt maturin

# Run Rust tests & build native benchmark binary
(cd rust_pqc && cargo test --release && cargo build --release --bin bench_native)

# Build & install Rust PyO3 extension
PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 maturin develop --release --manifest-path rust_pqc/Cargo.toml

# Run all 10 unit tests & generate benchmark JSON + plots
PYTHONPATH=. python3 -m unittest discover -s tests -v
PYTHONPATH=. python3 experiments/three_way_pqc_benchmark.py
```

### Windows (PowerShell)
```powershell
git clone https://github.com/aswani-a/quantum-and-pqc.git
cd quantum-and-pqc

python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt maturin

Push-Location rust_pqc; cargo test --release; cargo build --release --bin bench_native; Pop-Location

\$env:PYO3_USE_ABI3_FORWARD_COMPATIBILITY="1"
maturin develop --release --manifest-path rust_pqc\Cargo.toml

\$env:PYTHONPATH="."
python -m unittest discover -s tests -v
python experiments\three_way_pqc_benchmark.py
```
