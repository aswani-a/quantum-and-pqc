import unittest
import rust_pqc_bindings as rpqc
from src.foundations.bell_state import run_bell_state
from src.foundations.quantum_teleportation import run_quantum_teleportation
from src.foundations.deutsch_jozsa import run_deutsch_jozsa
from src.search.grovers_search import grover_2qubit_search
from src.search.bernstein_vazirani import run_bernstein_vazirani
from src.cryptanalysis.shors_period_finding import shor_factor_15
from src.cryptanalysis.bb84_qkd import run_bb84_protocol

class TestQuantumModules(unittest.TestCase):
    def test_bell_state_statistical_distribution(self):
        counts = run_bell_state(shots=2000)
        self.assertTrue(set(counts.keys()).issubset({"00", "11"}))
        self.assertAlmostEqual(counts.get("00", 0) / 2000, 0.5, delta=0.06)
        self.assertAlmostEqual(counts.get("11", 0) / 2000, 0.5, delta=0.06)

    def test_quantum_teleportation_multiple_states(self):
        self.assertEqual(run_quantum_teleportation("0", shots=256).get("0", 0), 256)
        self.assertEqual(run_quantum_teleportation("1", shots=256).get("1", 0), 256)
        self.assertEqual(run_quantum_teleportation("+", shots=256).get("0", 0), 256)
        self.assertEqual(run_quantum_teleportation("-", shots=256).get("1", 0), 256)

    def test_deutsch_jozsa_and_validation(self):
        self.assertEqual(run_deutsch_jozsa(3, "constant_zero", 256)["classification"], "CONSTANT")
        self.assertEqual(run_deutsch_jozsa(3, "constant_one", 256)["classification"], "CONSTANT")
        self.assertEqual(run_deutsch_jozsa(3, "balanced", 256)["classification"], "BALANCED")
        with self.assertRaises(ValueError):
            run_deutsch_jozsa(3, "invalid_oracle")

    def test_bernstein_vazirani_and_validation(self):
        self.assertEqual(run_bernstein_vazirani("110101", shots=256)["recovered_secret"], "110101")
        with self.assertRaises(ValueError):
            run_bernstein_vazirani("1021")

    def test_grover_all_targets_and_validation(self):
        for target in ("00", "01", "10", "11"):
            self.assertEqual(grover_2qubit_search(target, shots=256).get(target, 0), 256)
        with self.assertRaises(ValueError):
            grover_2qubit_search("111")

    def test_shor_all_coprime_bases_mod_15(self):
        for base in (2, 4, 7, 8, 11, 13):
            res = shor_factor_15(a=base, shots=512)
            self.assertEqual(res["recovered_factors"], [3, 5])

    def test_bb84_clean_vs_eavesdropper_qber(self):
        clean = run_bb84_protocol(num_bits=120, eavesdropper=False)
        self.assertEqual(clean["qber"], 0.0)
        self.assertFalse(clean["eavesdropper_detected"])

        attacked = run_bb84_protocol(num_bits=200, eavesdropper=True)
        self.assertGreater(attacked["qber"], 0.11)
        self.assertTrue(attacked["eavesdropper_detected"])

class TestRustPyO3Bindings(unittest.TestCase):
    def test_mlkem768_sizes_and_roundtrip(self):
        ek, dk = rpqc.mlkem_keygen()
        self.assertEqual(len(ek), 1184)
        self.assertEqual(len(dk), 2400)
        ss1, ct = rpqc.mlkem_encaps(ek)
        self.assertEqual(len(ss1), 32)
        self.assertEqual(len(ct), 1088)
        self.assertEqual(ss1, rpqc.mlkem_decaps(dk, ct))

    def test_mldsa65_sizes_and_roundtrip(self):
        pk, sk = rpqc.mldsa_keygen()
        self.assertEqual(len(pk), 1952)
        self.assertEqual(len(sk), 4032)
        sig = rpqc.mldsa_sign(sk, b"quantum-safe")
        self.assertEqual(len(sig), 3309)
        self.assertTrue(rpqc.mldsa_verify(pk, b"quantum-safe", sig))
        self.assertFalse(rpqc.mldsa_verify(pk, b"forged", sig))

    def test_slhdsa128f_sizes_and_roundtrip(self):
        pk, sk = rpqc.slhdsa_keygen()
        self.assertEqual(len(pk), 32)
        self.assertEqual(len(sk), 64)
        sig = rpqc.slhdsa_sign(sk, b"fips-205")
        self.assertEqual(len(sig), 17088)
        self.assertTrue(rpqc.slhdsa_verify(pk, b"fips-205", sig))
        self.assertFalse(rpqc.slhdsa_verify(pk, b"tampered", sig))


class TestMalformedPqcInputsAndBB84EdgeCases(unittest.TestCase):
    def test_mlkem_rejects_malformed_lengths(self):
        ek, dk = rpqc.mlkem_keygen()
        _, ct = rpqc.mlkem_encaps(ek)
        with self.assertRaises(ValueError):
            rpqc.mlkem_encaps(b"bad-ek")
        with self.assertRaises(ValueError):
            rpqc.mlkem_decaps(b"bad-dk", ct)
        with self.assertRaises(ValueError):
            rpqc.mlkem_decaps(dk, b"bad-ct")

    def test_mldsa_rejects_malformed_lengths(self):
        pk, sk = rpqc.mldsa_keygen()
        sig = rpqc.mldsa_sign(sk, b"msg")
        with self.assertRaises(ValueError):
            rpqc.mldsa_sign(b"bad-sk", b"msg")
        with self.assertRaises(ValueError):
            rpqc.mldsa_verify(b"bad-pk", b"msg", sig)
        with self.assertRaises(ValueError):
            rpqc.mldsa_verify(pk, b"msg", b"bad-sig")

    def test_slhdsa_rejects_malformed_lengths(self):
        pk, sk = rpqc.slhdsa_keygen()
        sig = rpqc.slhdsa_sign(sk, b"msg")
        with self.assertRaises(ValueError):
            rpqc.slhdsa_sign(b"bad-sk", b"msg")
        with self.assertRaises(ValueError):
            rpqc.slhdsa_verify(b"bad-pk", b"msg", sig)
        with self.assertRaises(ValueError):
            rpqc.slhdsa_verify(pk, b"msg", b"bad-sig")

    def test_bb84_seeded_reproducibility_and_validation(self):
        with self.assertRaises(ValueError):
            run_bb84_protocol(num_bits=0)
        clean = run_bb84_protocol(num_bits=120, eavesdropper=False, seed=42)
        self.assertEqual(clean["qber"], 0.0)
        self.assertFalse(clean["eavesdropper_detected"])

        attacked = run_bb84_protocol(num_bits=200, eavesdropper=True, seed=42)
        attacked_repeat = run_bb84_protocol(num_bits=200, eavesdropper=True, seed=42)
        self.assertEqual(attacked, attacked_repeat)
        attacked_repeat = run_bb84_protocol(num_bits=200, eavesdropper=True, seed=42)
        self.assertEqual(attacked, attacked_repeat)
        self.assertGreater(attacked["qber"], 0.11)
        self.assertTrue(attacked["eavesdropper_detected"])

if __name__ == "__main__":
    unittest.main()
