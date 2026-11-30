import unittest
import rust_pqc_bindings as rpqc
from src.foundations.bell_state import run_bell_state
from src.foundations.quantum_teleportation import run_quantum_teleportation
from src.foundations.deutsch_jozsa import run_deutsch_jozsa
from src.search.grovers_search import grover_2qubit_search
from src.search.bernstein_vazirani import run_bernstein_vazirani
from src.cryptanalysis.shors_period_finding import shor_factor_15
from src.cryptanalysis.bb84_qkd import run_bb84_protocol

class TestQuantumAndRustPQC(unittest.TestCase):
    def test_bell_state_entanglement(self):
        counts = run_bell_state(shots=500)
        self.assertTrue(set(counts.keys()).issubset({"00", "11"}))

    def test_quantum_teleportation_fidelity(self):
        counts = run_quantum_teleportation(prepare_one=True, shots=256)
        self.assertEqual(counts.get("1", 0), 256)

    def test_deutsch_jozsa(self):
        self.assertEqual(run_deutsch_jozsa(3, "constant_one", 256)["classification"], "CONSTANT")
        self.assertEqual(run_deutsch_jozsa(3, "balanced", 256)["classification"], "BALANCED")

    def test_grover_finds_target(self):
        self.assertEqual(grover_2qubit_search("11", shots=500).get("11", 0), 500)

    def test_bernstein_vazirani_secret(self):
        self.assertEqual(run_bernstein_vazirani("110101", shots=256)["recovered_secret"], "110101")

    def test_shor_factors_15(self):
        self.assertEqual(shor_factor_15(shots=500)["recovered_factors"], [3, 5])

    def test_bb84_clean_channel(self):
        res = run_bb84_protocol(num_bits=50, eavesdropper=False)
        self.assertEqual(res["qber"], 0.0)
        self.assertFalse(res["eavesdropper_detected"])

    def test_pyo3_mldsa_sign_verify(self):
        pk, sk = rpqc.mldsa_keygen()
        sig = rpqc.mldsa_sign(sk, b"quantum-safe")
        self.assertTrue(rpqc.mldsa_verify(pk, b"quantum-safe", sig))
        self.assertFalse(rpqc.mldsa_verify(pk, b"forged", sig))

    def test_pyo3_mlkem_handshake(self):
        ek, dk = rpqc.mlkem_keygen()
        ss1, ct = rpqc.mlkem_encaps(ek)
        ss2 = rpqc.mlkem_decaps(dk, ct)
        self.assertEqual(ss1, ss2)

if __name__ == "__main__":
    unittest.main()

class TestFips205SlhDsa(unittest.TestCase):
    def test_pyo3_slhdsa_sign_verify(self):
        pk, sk = rpqc.slhdsa_keygen()
        self.assertEqual(len(pk), 32)
        sig = rpqc.slhdsa_sign(sk, b"fips-205-message")
        self.assertEqual(len(sig), 17088)
        self.assertTrue(rpqc.slhdsa_verify(pk, b"fips-205-message", sig))
        self.assertFalse(rpqc.slhdsa_verify(pk, b"tampered-message", sig))
