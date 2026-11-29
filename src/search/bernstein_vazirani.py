from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

def run_bernstein_vazirani(secret_string: str = "10110", shots: int = 512) -> dict:
    n = len(secret_string)
    qc = QuantumCircuit(n + 1, n)
    qc.x(n)
    qc.h(n)
    for q in range(n):
        qc.h(q)

    for idx, bit in enumerate(reversed(secret_string)):
        if bit == "1":
            qc.cx(idx, n)

    for q in range(n):
        qc.h(q)
        qc.measure(q, q)

    counts = AerSimulator().run(qc, shots=shots).result().get_counts()
    recovered = max(counts, key=counts.get)
    return {"expected_secret": secret_string, "recovered_secret": recovered, "counts": counts}
