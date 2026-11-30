from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

VALID_ORACLES = {"constant_zero", "constant_one", "balanced"}

def run_deutsch_jozsa(num_qubits: int = 3, oracle_type: str = "balanced", shots: int = 512) -> dict:
    if num_qubits < 1:
        raise ValueError("num_qubits must be >= 1")
    if oracle_type not in VALID_ORACLES:
        raise ValueError(f"Unsupported oracle_type '{oracle_type}'. Expected one of {sorted(VALID_ORACLES)}.")

    qc = QuantumCircuit(num_qubits + 1, num_qubits)
    qc.x(num_qubits)
    qc.h(num_qubits)
    for q in range(num_qubits):
        qc.h(q)

    if oracle_type == "balanced":
        for q in range(num_qubits):
            qc.cx(q, num_qubits)
    elif oracle_type == "constant_one":
        qc.x(num_qubits)

    for q in range(num_qubits):
        qc.h(q)
        qc.measure(q, q)

    counts = AerSimulator().run(qc, shots=shots).result().get_counts()
    classification = "CONSTANT" if counts.get("0" * num_qubits, 0) == shots else "BALANCED"
    return {"oracle_type": oracle_type, "classification": classification, "counts": counts}
