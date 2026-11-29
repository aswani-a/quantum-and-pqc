import unittest
from src.foundations.bell_state import run_bell_state
from src.search.grovers_search import grover_2qubit_search
from src.cryptanalysis.shors_period_finding import shor_factor_15

class TestQuantumAlgorithms(unittest.TestCase):
    def test_bell_state_entanglement(self):
        counts = run_bell_state(shots=500)
        # Only '00' and '11' should appear in an ideal Bell state
        self.assertTrue(set(counts.keys()).issubset({"00", "11"}))

    def test_grover_finds_target(self):
        counts = grover_2qubit_search("11", shots=500)
        self.assertEqual(counts.get("11", 0), 500)

    def test_shor_factors_15(self):
        res = shor_factor_15(shots=500)
        self.assertEqual(res["recovered_factors"], [3, 5])

if __name__ == "__main__":
    unittest.main()

from src.cryptanalysis.bb84_qkd import run_bb84_protocol
from src.foundations.quantum_teleportation import run_quantum_teleportation

class TestQKDAndTeleportation(unittest.TestCase):
    def test_bb84_clean_channel_zero_qber(self):
        res = run_bb84_protocol(num_bits=50, eavesdropper=False)
        self.assertEqual(res["qber"], 0.0)
        self.assertFalse(res["eavesdropper_detected"])

    def test_quantum_teleportation_fidelity(self):
        counts = run_quantum_teleportation(prepare_one=True, shots=256)
        self.assertEqual(counts.get("1", 0), 256)

from src.foundations.deutsch_jozsa import run_deutsch_jozsa
from src.search.bernstein_vazirani import run_bernstein_vazirani

class TestOracleAlgorithms(unittest.TestCase):
    def test_deutsch_jozsa_constant_and_balanced(self):
        res_const = run_deutsch_jozsa(3, "constant_one", shots=256)
        res_bal = run_deutsch_jozsa(3, "balanced", shots=256)
        self.assertEqual(res_const["classification"], "CONSTANT")
        self.assertEqual(res_bal["classification"], "BALANCED")

    def test_bernstein_vazirani_secret_recovery(self):
        secret = "110101"
        res = run_bernstein_vazirani(secret, shots=256)
        self.assertEqual(res["recovered_secret"], secret)

import rust_pqc_bindings as rpqc

class TestRustPyO3Bindings(unittest.TestCase):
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
