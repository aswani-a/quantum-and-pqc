from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

def grover_2qubit_search(target_state: str = "11", shots: int = 1024) -> dict:
    """
    Runs Grover's search on a 2-qubit search space (4 items) to find target_state
    in a single oracle query (vs. up to 4 classically).
    """
    qc = QuantumCircuit(2, 2)

    # 1. Initialize uniform superposition
    qc.h([0, 1])

    # 2. Oracle: flip phase of target_state
    if target_state == "00":
        qc.x([0, 1])
        qc.cz(0, 1)
        qc.x([0, 1])
    elif target_state == "01":
        qc.x(1)
        qc.cz(0, 1)
        qc.x(1)
    elif target_state == "10":
        qc.x(0)
        qc.cz(0, 1)
        qc.x(0)
    else:  # "11"
        qc.cz(0, 1)

    # 3. Diffuser (Amplitude Amplification)
    qc.h([0, 1])
    qc.x([0, 1])
    qc.cz(0, 1)
    qc.x([0, 1])
    qc.h([0, 1])

    qc.measure([0, 1], [0, 1])

    simulator = AerSimulator()
    result = simulator.run(qc, shots=shots).result()
    return result.get_counts()

if __name__ == "__main__":
    counts = grover_2qubit_search("11")
    print("Grover Search (Target '11') Counts:", counts)
