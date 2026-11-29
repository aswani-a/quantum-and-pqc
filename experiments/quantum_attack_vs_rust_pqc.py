import statistics
import time
import rust_pqc_bindings as rpqc
from src.cryptanalysis.shors_period_finding import shor_factor_15

def main():
    print("=== Part 1: Quantum Cryptanalysis Simulation (Qiskit Shor's Period-Finding) ===")
    shor_res = shor_factor_15(shots=512)
    print(f"Target RSA Modulus N = 15 -> Quantum Circuit Recovered Factors: {shor_res['recovered_factors']}\n")

    print("=== Part 2: Native Rust Post-Quantum Defense (via PyO3 Bindings) ===")
    ek, dk = rpqc.mlkem_keygen()
    ss_ai, ct = rpqc.mlkem_encaps(ek)
    ss_gate = rpqc.mlkem_decaps(dk, ct)
    assert ss_ai == ss_gate
    print(f"[ML-KEM-768] Shared secret verified (EK: {len(ek)} B, CT: {len(ct)} B)")

    pk, sk = rpqc.mldsa_keygen()
    msg = b'{"action":"BLOCK_IP","target":"10.0.0.99"}'
    sig = rpqc.mldsa_sign(sk, msg)
    assert rpqc.mldsa_verify(pk, msg, sig) is True
    assert rpqc.mldsa_verify(pk, b'{"action":"BLOCK_IP","target":"10.0.0.1"}', sig) is False
    print(f"[ML-DSA-65]  Valid signature verified & tampered payload rejected (Sig: {len(sig)} B)\n")

    sign_t, verify_t, kem_t = [], [], []
    for _ in range(100):
        t0 = time.perf_counter()
        s = rpqc.mldsa_sign(sk, msg)
        sign_t.append((time.perf_counter() - t0) * 1000)

        t0 = time.perf_counter()
        assert rpqc.mldsa_verify(pk, msg, s)
        verify_t.append((time.perf_counter() - t0) * 1000)

        t0 = time.perf_counter()
        _, c = rpqc.mlkem_encaps(ek)
        _ = rpqc.mlkem_decaps(dk, c)
        kem_t.append((time.perf_counter() - t0) * 1000)

    print("=== Native Rust PQC Latency via Python FFI (100-Run Avg) ===")
    print(f"ML-DSA-65 Sign Avg:       {statistics.mean(sign_t):.4f} ms")
    print(f"ML-DSA-65 Verify Avg:     {statistics.mean(verify_t):.4f} ms")
    print(f"ML-KEM-768 Handshake Avg: {statistics.mean(kem_t):.4f} ms")

if __name__ == "__main__":
    main()
