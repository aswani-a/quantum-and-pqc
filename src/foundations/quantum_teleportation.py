from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

def run_quantum_teleportation(prepare_one: bool = True, shots: int = 512) -> dict:
    qc = QuantumCircuit(3, 1)
    if prepare_one:
        qc.x(0)
    qc.h(1)
    qc.cx(1, 2)
    qc.cx(0, 1)
    qc.h(0)
    qc.cx(1, 2)
    qc.cz(0, 2)
    qc.measure(2, 0)
    return AerSimulator().run(qc, shots=shots).result().get_counts()
