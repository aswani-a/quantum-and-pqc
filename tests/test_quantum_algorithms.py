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
