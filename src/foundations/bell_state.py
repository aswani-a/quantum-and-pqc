from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

def run_bell_state(shots: int = 1024) -> dict:
    """Creates and measures a maximally entangled Bell state |Phi+> = (|00> + |11>)/sqrt(2)."""
    qc = QuantumCircuit(2, 2)
    qc.h(0)           # Put qubit 0 into superposition
    qc.cx(0, 1)       # Entangle qubit 0 and qubit 1
    qc.measure([0, 1], [0, 1])

    simulator = AerSimulator()
    job = simulator.run(qc, shots=shots)
    counts = job.result().get_counts()
    return counts

if __name__ == "__main__":
    print("Bell State |Phi+> Measurement Counts:", run_bell_state())
