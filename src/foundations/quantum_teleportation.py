from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

VALID_STATES = {"0", "1", "+", "-"}

def run_quantum_teleportation(state: str = "1", shots: int = 512) -> dict:
    """
    Circuit-level quantum teleportation using coherent controlled-X and controlled-Z
    corrections (deferred measurement principle) rather than classical feed-forward.
    Supports basis states '|0>', '|1>' (measured in Z) and '|+>', '|->' (measured in X).
    """
    if state not in VALID_STATES:
        raise ValueError(f"state must be one of {sorted(VALID_STATES)}, got '{state}'.")

    qc = QuantumCircuit(3, 1)
    if state == "1":
        qc.x(0)
    elif state == "+":
        qc.h(0)
    elif state == "-":
        qc.x(0)
        qc.h(0)

    qc.h(1)
    qc.cx(1, 2)
    qc.cx(0, 1)
    qc.h(0)
    qc.cx(1, 2)
    qc.cz(0, 2)

    if state in {"+", "-"}:
        qc.h(2)
    qc.measure(2, 0)

    return AerSimulator().run(qc, shots=shots).result().get_counts()
