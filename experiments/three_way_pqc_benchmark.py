import json
import os
import platform
import statistics
import subprocess
import sys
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

def compute_stats(samples_ms: list[float]) -> dict:
    sorted_s = sorted(samples_ms)
    p95_idx = min(len(sorted_s) - 1, int(0.95 * len(sorted_s)))
    return {
        "mean_ms": round(statistics.mean(samples_ms), 4),
        "median_ms": round(statistics.median(samples_ms), 4),
        "p95_ms": round(sorted_s[p95_idx], 4),
    }

def benchmark_pure_python(warmup: int = 10, iterations: int = 100) -> dict:
    pk, sk = ML_DSA_65.keygen()
    sig = ML_DSA_65.sign(sk, MSG)
    ek, dk = ML_KEM_768.keygen()

    for _ in range(warmup):
        _ = ML_DSA_65.sign(sk, MSG)
        _ = ML_DSA_65.verify(pk, MSG, sig)
        _, ct = ML_KEM_768.encaps(ek)
        _ = ML_KEM_768.decaps(dk, ct)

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
        "mldsa_sign": compute_stats(sign_t),
        "mldsa_verify": compute_stats(verify_t),
        "mlkem_handshake": compute_stats(kem_t),
    }

def benchmark_rust_pyo3(warmup: int = 10, iterations: int = 100) -> dict:
    pk, sk = rpqc.mldsa_keygen()
    sig = rpqc.mldsa_sign(sk, MSG)
    ek, dk = rpqc.mlkem_keygen()

    for _ in range(warmup):
        _ = rpqc.mldsa_sign(sk, MSG)
        _ = rpqc.mldsa_verify(pk, MSG, sig)
        _, ct = rpqc.mlkem_encaps(ek)
        _ = rpqc.mlkem_decaps(dk, ct)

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
        "mldsa_sign": compute_stats(sign_t),
        "mldsa_verify": compute_stats(verify_t),
        "mlkem_handshake": compute_stats(kem_t),
    }

def benchmark_native_rust() -> dict:
    bin_path = "./rust_pqc/target/release/bench_native.exe" if os.name == "nt" else "./rust_pqc/target/release/bench_native"
    out = subprocess.check_output([bin_path], text=True)
    raw = json.loads(out.strip())
    return {
        "mldsa_sign": {"mean_ms": round(raw["mldsa_sign_ms"], 4)},
        "mldsa_verify": {"mean_ms": round(raw["mldsa_verify_ms"], 4)},
        "mlkem_handshake": {"mean_ms": round(raw["mlkem_handshake_ms"], 4)},
    }

def plot_three_way_comparison(py_res: dict, ffi_res: dict, nat_res: dict):
    ops = ["ML-DSA-65 Sign", "ML-DSA-65 Verify", "ML-KEM-768 Handshake"]
    py_vals = [py_res["mldsa_sign"]["mean_ms"], py_res["mldsa_verify"]["mean_ms"], py_res["mlkem_handshake"]["mean_ms"]]
    ffi_vals = [ffi_res["mldsa_sign"]["mean_ms"], ffi_res["mldsa_verify"]["mean_ms"], ffi_res["mlkem_handshake"]["mean_ms"]]
    nat_vals = [nat_res["mldsa_sign"]["mean_ms"], nat_res["mldsa_verify"]["mean_ms"], nat_res["mlkem_handshake"]["mean_ms"]]

    x = np.arange(len(ops))
    width = 0.25

    fig, ax = plt.subplots(figsize=(8.2, 4.5))
    ax.bar(x - width, py_vals, width, label="Pure Python (dilithium-py / kyber-py)", color="#4C72B0")
    ax.bar(x, ffi_vals, width, label="Rust via PyO3 Bindings", color="#DD8452")
    ax.bar(x + width, nat_vals, width, label="Pure Native Rust Binary", color="#55A868")

    ax.set_yscale("log")
    ax.set_ylabel("Mean Latency (ms, log scale)")
    ax.set_title("3-Way PQC Latency: Pure Python vs. Rust PyO3 vs. Native Rust")
    ax.set_xticks(x)
    ax.set_xticklabels(ops)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig("results/three_way_pqc_latency.png", dpi=300)
    plt.close()

if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)
    shor_factor_15(a=7, save_diagram_path="results/shor_circuit.png")

    py_res = benchmark_pure_python(warmup=10, iterations=100)
    ffi_res = benchmark_rust_pyo3(warmup=10, iterations=100)
    nat_res = benchmark_native_rust()

    report = {
        "environment": {
            "os": f"{platform.system()} {platform.release()}",
            "machine": platform.machine(),
            "python_version": sys.version.split(),
        },
        "pure_python": py_res,
        "rust_pyo3": ffi_res,
        "native_rust": nat_res,
    }
    with open("results/benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"Environment: {report['environment']['os']} ({report['environment']['machine']}) | Python {report['environment']['python_version']}\n")
    print(f"{'Operation':<22} | {'Py Mean':<10} | {'PyO3 Mean':<10} | {'PyO3 Med':<10} | {'PyO3 P95':<10} | {'Native Mean':<11}")
    print("-" * 86)
    for key, label in [
        ("mldsa_sign", "ML-DSA-65 Sign"),
        ("mldsa_verify", "ML-DSA-65 Verify"),
        ("mlkem_handshake", "ML-KEM-768 Handshake"),
    ]:
        print(
            f"{label:<22} | "
            f"{py_res[key]['mean_ms']:<10.4f} | "
            f"{ffi_res[key]['mean_ms']:<10.4f} | "
            f"{ffi_res[key]['median_ms']:<10.4f} | "
            f"{ffi_res[key]['p95_ms']:<10.4f} | "
            f"{nat_res[key]['mean_ms']:<11.4f}"
        )

    plot_three_way_comparison(py_res, ffi_res, nat_res)
    print("\nSaved results/benchmark_results.json, results/three_way_pqc_latency.png, and results/shor_circuit.png")
