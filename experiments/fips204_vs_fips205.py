import statistics
import time
import rust_pqc_bindings as rpqc

MSG = b'{"action":"BLOCK_IP","target":"10.0.0.99","policy_id":"POL-DDOS-01"}'

def benchmark_signatures(iterations: int = 25):
    # FIPS 204: ML-DSA-65 (Lattice-based)
    ml_pk, ml_sk = rpqc.mldsa_keygen()
    ml_sig = rpqc.mldsa_sign(ml_sk, MSG)

    ml_sign_t, ml_verify_t = [], []
    for _ in range(iterations):
        t0 = time.perf_counter()
        s = rpqc.mldsa_sign(ml_sk, MSG)
        ml_sign_t.append((time.perf_counter() - t0) * 1000)

        t0 = time.perf_counter()
        assert rpqc.mldsa_verify(ml_pk, MSG, s)
        ml_verify_t.append((time.perf_counter() - t0) * 1000)

    # FIPS 205: SLH-DSA-SHA2-128f (Stateless Hash-based)
    slh_pk, slh_sk = rpqc.slhdsa_keygen()
    slh_sig = rpqc.slhdsa_sign(slh_sk, MSG)

    slh_sign_t, slh_verify_t = [], []
    for _ in range(iterations):
        t0 = time.perf_counter()
        s = rpqc.slhdsa_sign(slh_sk, MSG)
        slh_sign_t.append((time.perf_counter() - t0) * 1000)

        t0 = time.perf_counter()
        assert rpqc.slhdsa_verify(slh_pk, MSG, s)
        slh_verify_t.append((time.perf_counter() - t0) * 1000)

    print(f"=== NIST Signature Standards Comparison ({iterations}-Run Avg via Rust PyO3) ===")
    print(f"{'Metric':<24} | {'FIPS 204 (ML-DSA-65)':<22} | {'FIPS 205 (SLH-DSA-128f)':<22}")
    print("-" * 75)
    print(f"{'Underlying Math':<24} | {'Module-Lattice':<22} | {'Stateless Hash-Based':<22}")
    print(f"{'Public Key Size (B)':<24} | {len(ml_pk):<22} | {len(slh_pk):<22}")
    print(f"{'Signature Size (B)':<24} | {len(ml_sig):<22} | {len(slh_sig):<22}")
    print(f"{'Sign Latency Avg (ms)':<24} | {statistics.mean(ml_sign_t):<22.4f} | {statistics.mean(slh_sign_t):<22.4f}")
    print(f"{'Verify Latency Avg (ms)':<24} | {statistics.mean(ml_verify_t):<22.4f} | {statistics.mean(slh_verify_t):<22.4f}")

if __name__ == "__main__":
    benchmark_signatures(25)
