from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

def run_bernstein_vazirani(secret_string: str = "10110", shots: int = 512) -> dict:
    """
    Finds the hidden bitstring `secret_string` in a single oracle query.
    Note: Qiskit uses little-endian bit ordering (rightmost bit is qubit 0).
    """
    n = len(secret_string)
    qc = QuantumCircuit(n + 1, n)

    # 1. Prepare ancilla in |-> and input qubits in superposition
    qc.x(n)
    qc.h(n)
    for q in range(n):
        qc.h(q)

    # 2. Oracle encodes s * x (mod 2) using CNOTs where bit of s is '1'
    for idx, bit in enumerate(reversed(secret_string)):
        if bit == "1":
            qc.cx(idx, n)

    # 3. Interference via Hadamard gates & measurement
    for q in range(n):
        qc.h(q)
        qc.measure(q, q)

    simulator = AerSimulator()
    counts = simulator.run(qc, shots=shots).result().get_counts()
    recovered = max(counts, key=counts.get)

    return {"expected_secret": secret_string, "recovered_secret": recovered, "counts": counts}

if __name__ == "__main__":
    print("Bernstein-Vazirani Result:", run_bernstein_vazirani("10110"))
