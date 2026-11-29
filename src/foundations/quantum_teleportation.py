from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

def run_quantum_teleportation(prepare_one: bool = True, shots: int = 512) -> dict:
    """
    Teleports qubit 0's state to qubit 2 using an entangled Bell pair (qubits 1 & 2).
    """
    qc = QuantumCircuit(3, 1)

    # 1. Prepare secret state on q0 (|1> if prepare_one else |0>)
    if prepare_one:
        qc.x(0)

    # 2. Create entangled Bell pair between Alice (q1) and Bob (q2)
    qc.h(1)
    qc.cx(1, 2)

    # 3. Bell measurement on q0 and q1
    qc.cx(0, 1)
    qc.h(0)

    # 4. Coherent quantum corrections on Bob's qubit (q2)
    qc.cx(1, 2)
    qc.cz(0, 2)

    # 5. Measure Bob's teleported qubit (q2)
    qc.measure(2, 0)

    simulator = AerSimulator()
    counts = simulator.run(qc, shots=shots).result().get_counts()
    return counts

if __name__ == "__main__":
    print("Teleported |1> State Counts:", run_quantum_teleportation(prepare_one=True))
