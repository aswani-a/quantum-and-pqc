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
