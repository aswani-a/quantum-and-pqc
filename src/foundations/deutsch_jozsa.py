from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

def run_deutsch_jozsa(num_qubits: int = 3, oracle_type: str = "balanced", shots: int = 512) -> dict:
    """
    Runs the Deutsch-Jozsa algorithm on n input qubits + 1 ancilla qubit.
    - If all input qubits measure '00...0', the function is CONSTANT.
    - Otherwise, the function is BALANCED.
    """
    qc = QuantumCircuit(num_qubits + 1, num_qubits)

    # 1. Initialize ancilla qubit to |-> = H(X|0>)
    qc.x(num_qubits)
    qc.h(num_qubits)

    # 2. Put all input qubits into uniform superposition
    for q in range(num_qubits):
        qc.h(q)

    # 3. Apply Oracle U_f
    if oracle_type == "balanced":
        # Balanced oracle: CNOT from each input qubit to ancilla
        for q in range(num_qubits):
            qc.cx(q, num_qubits)
    elif oracle_type == "constant_one":
        # Constant f(x) = 1: flip ancilla unconditionally
        qc.x(num_qubits)
    # For "constant_zero", oracle is identity (do nothing)

    # 4. Apply Hadamard gates to input qubits and measure
    for q in range(num_qubits):
        qc.h(q)
        qc.measure(q, q)

    simulator = AerSimulator()
    counts = simulator.run(qc, shots=shots).result().get_counts()
    zero_state = "0" * num_qubits
    classification = "CONSTANT" if counts.get(zero_state, 0) == shots else "BALANCED"

    return {"oracle_type": oracle_type, "classification": classification, "counts": counts}

if __name__ == "__main__":
    print("Constant Oracle Test:", run_deutsch_jozsa(3, "constant_zero"))
    print("Balanced Oracle Test:", run_deutsch_jozsa(3, "balanced"))
