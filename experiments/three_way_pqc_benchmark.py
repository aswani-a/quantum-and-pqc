import json
import statistics
import subprocess
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from dilithium_py.ml_dsa import ML_DSA_65
from kyber_py.ml_kem import ML_KEM_768
import rust_pqc_bindings as rpqc
from src.cryptanalysis.shors_period_finding import shor_factor_15

MSG = b'{"action":"BLOCK_IP","target":"10.0.0.99"}'

def benchmark_pure_python(iterations=100):
    pk, sk = ML_DSA_65.keygen()
    sig = ML_DSA_65.sign(sk, MSG)
    ek, dk = ML_KEM_768.keygen()

    sign_t, verify_t, kem_t = [], [], []
    for _ in range(iterations):
        t0 = time.perf_counter()
        _ = ML_DSA_65.sign(sk, MSG)
        sign_t.append((time.perf_counter() - t0) * 1000)

        t0 = time.perf_counter()
        assert ML_DSA_65.verify(pk, MSG, sig)
        verify_t.append((time.perf_counter() - t0) * 1000)

        t0 = time.perf_counter()
        _, ct = ML_KEM_768.encaps(ek)
        _ = ML_KEM_768.decaps(dk, ct)
        kem_t.append((time.perf_counter() - t0) * 1000)

    return {
        "mldsa_sign_ms": statistics.mean(sign_t),
        "mldsa_verify_ms": statistics.mean(verify_t),
        "mlkem_handshake_ms": statistics.mean(kem_t),
    }

def benchmark_rust_pyo3(iterations=100):
    pk, sk = rpqc.mldsa_keygen()
    sig = rpqc.mldsa_sign(sk, MSG)
    ek, dk = rpqc.mlkem_keygen()

    sign_t, verify_t, kem_t = [], [], []
    for _ in range(iterations):
        t0 = time.perf_counter()
        _ = rpqc.mldsa_sign(sk, MSG)
        sign_t.append((time.perf_counter() - t0) * 1000)

        t0 = time.perf_counter()
        assert rpqc.mldsa_verify(pk, MSG, sig)
        verify_t.append((time.perf_counter() - t0) * 1000)

        t0 = time.perf_counter()
        _, ct = rpqc.mlkem_encaps(ek)
        _ = rpqc.mlkem_decaps(dk, ct)
        kem_t.append((time.perf_counter() - t0) * 1000)

    return {
        "mldsa_sign_ms": statistics.mean(sign_t),
        "mldsa_verify_ms": statistics.mean(verify_t),
        "mlkem_handshake_ms": statistics.mean(kem_t),
    }

def benchmark_native_rust():
    out = subprocess.check_output(["./rust_pqc/target/release/bench_native"], text=True)
    return json.loads(out.strip())

def plot_three_way_comparison(py_res, ffi_res, native_res):
    ops = ["ML-DSA-65 Sign", "ML-DSA-65 Verify", "ML-KEM-768 Handshake"]
    py_vals = [py_res["mldsa_sign_ms"], py_res["mldsa_verify_ms"], py_res["mlkem_handshake_ms"]]
    ffi_vals = [ffi_res["mldsa_sign_ms"], ffi_res["mldsa_verify_ms"], ffi_res["mlkem_handshake_ms"]]
    nat_vals = [native_res["mldsa_sign_ms"], native_res["mldsa_verify_ms"], native_res["mlkem_handshake_ms"]]

    x = np.arange(len(ops))
    width = 0.25

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(x - width, py_vals, width, label="Pure Python (dilithium-py / kyber-py)", color="#4C72B0")
    ax.bar(x, ffi_vals, width, label="Rust via PyO3 FFI (Python Bindings)", color="#DD8452")
    ax.bar(x + width, nat_vals, width, label="Pure Native Rust (Zero-FFI Binary)", color="#55A868")

    ax.set_yscale("log")
    ax.set_ylabel("Average Latency (ms, log scale)")
    ax.set_title("3-Way PQC Performance: Pure Python vs. Rust PyO3 FFI vs. Native Rust")
    ax.set_xticks(x)
    ax.set_xticklabels(ops)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig("results/three_way_pqc_latency.png", dpi=300)
    plt.close()

if __name__ == "__main__":
    print("Generating Shor's quantum circuit diagram...")
    shor_factor_15(a=7, save_diagram_path="results/shor_circuit.png")

    print("Running 100-iteration 3-way PQC benchmarks...")
    py_res = benchmark_pure_python(100)
    ffi_res = benchmark_rust_pyo3(100)
    nat_res = benchmark_native_rust()

    print("\n=== 3-Way PQC Latency & PyO3 FFI Overhead (100-Run Avg, ms) ===")
    print(f"{'Operation':<22} | {'Pure Python':<12} | {'Rust (PyO3)':<12} | {'Native Rust':<12} | {'FFI Overhead':<12}")
    print("-" * 80)
    for key, label in [
        ("mldsa_sign_ms", "ML-DSA-65 Sign"),
        ("mldsa_verify_ms", "ML-DSA-65 Verify"),
        ("mlkem_handshake_ms", "ML-KEM-768 Handshake"),
    ]:
        overhead = max(0.0, ffi_res[key] - nat_res[key])
        print(f"{label:<22} | {py_res[key]:<12.4f} | {ffi_res[key]:<12.4f} | {nat_res[key]:<12.4f} | +{overhead:<11.4f}")

    plot_three_way_comparison(py_res, ffi_res, nat_res)
    print("\nSaved charts to results/three_way_pqc_latency.png and results/shor_circuit.png")
