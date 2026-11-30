from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

VALID_TARGETS_2Q = ("00", "01", "10", "11")

def grover_2qubit_search(target_state: str = "11", shots: int = 1024) -> dict:
    if target_state not in VALID_TARGETS_2Q:
        raise ValueError(f"target_state must be one of {VALID_TARGETS_2Q}, got '{target_state}'.")

    qc = QuantumCircuit(2, 2)
    qc.h((0, 1))

    if target_state == "00":
        qc.x((0, 1))
        qc.cz(0, 1)
        qc.x((0, 1))
    elif target_state == "01":
        qc.x(1)
        qc.cz(0, 1)
        qc.x(1)
    elif target_state == "10":
        qc.x(0)
        qc.cz(0, 1)
        qc.x(0)
    else:
        qc.cz(0, 1)

    qc.h((0, 1))
    qc.x((0, 1))
    qc.cz(0, 1)
    qc.x((0, 1))
    qc.h((0, 1))
    qc.measure((0, 1), (0, 1))

    return AerSimulator().run(qc, shots=shots).result().get_counts()

if __name__ == "__main__":
    print("Grover Search ('11') Counts:", grover_2qubit_search("11"))
