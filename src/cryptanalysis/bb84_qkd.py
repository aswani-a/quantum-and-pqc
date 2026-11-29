import random
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

def run_bb84_protocol(num_bits: int = 64, eavesdropper: bool = False) -> dict:
    simulator = AerSimulator()
    alice_bits = [random.randint(0, 1) for _ in range(num_bits)]
    alice_bases = [random.choice(["Z", "X"]) for _ in range(num_bits)]
    bob_bases = [random.choice(["Z", "X"]) for _ in range(num_bits)]
    eve_bases = [random.choice(["Z", "X"]) for _ in range(num_bits)]
    bob_results = []

    for i in range(num_bits):
        qc = QuantumCircuit(1, 1)
        if alice_bits[i] == 1:
            qc.x(0)
        if alice_bases[i] == "X":
            qc.h(0)

        if eavesdropper:
            if eve_bases[i] == "X":
                qc.h(0)
            qc.measure(0, 0)
            eve_bit = int(next(iter(simulator.run(qc, shots=1).result().get_counts().keys())))
            qc = QuantumCircuit(1, 1)
            if eve_bit == 1:
                qc.x(0)
            if eve_bases[i] == "X":
                qc.h(0)

        if bob_bases[i] == "X":
            qc.h(0)
        qc.measure(0, 0)
        bob_results.append(int(next(iter(simulator.run(qc, shots=1).result().get_counts().keys()))))

    sifted_a = [alice_bits[i] for i in range(num_bits) if alice_bases[i] == bob_bases[i]]
    sifted_b = [bob_results[i] for i in range(num_bits) if alice_bases[i] == bob_bases[i]]
    errors = sum(1 for a, b in zip(sifted_a, sifted_b) if a != b)
    qber = (errors / len(sifted_a)) if sifted_a else 0.0

    return {
        "sifted_key_length": len(sifted_a),
        "qber": round(qber, 3),
        "eavesdropper_detected": qber > 0.11,
    }
