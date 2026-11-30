# Quantum & Post-Quantum Algorithms Lab (Qiskit + Rust PyO3)

[![Unified Qiskit + Rust PyO3 CI](https://github.com)](https://github.com)
[![License: MIT](https://shields.io)](LICENSE)

An educational and systems-benchmarking repository combining **Qiskit 2.x** quantum circuits with native **Rust** implementations of NIST Post-Quantum Cryptography standards (**FIPS 203 ML-KEM-768**, **FIPS 204 ML-DSA-65**, and **FIPS 205 SLH-DSA-SHA2-128f**) exposed to Python via **PyO3 + maturin**.

## Summary of Contents
* **Quantum Computing (`src/`)**: Bell states, quantum teleportation, Deutsch–Jozsa, Bernstein–Vazirani, Grover's search, Shor's period-finding ($N=15$), and BB84 QKD.
* **Native Rust PQC (`rust_pqc/`)**: FIPS 203, 204, and 205 implementations with strict byte-size validations and zeroization safety.
* **Benchmarks & Build Steps**: Includes a 100-run latency comparison (Pure Python vs. Rust PyO3 vs. Native Rust) and cross-platform setup instructions.

For the complete repository documentation, code layout, benchmark tables, and build scripts, please refer to the full repository content on GitHub or your local project files.
