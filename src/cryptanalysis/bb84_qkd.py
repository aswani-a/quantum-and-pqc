import random
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

def run_bb84_protocol(num_bits: int = 64, eavesdropper: bool = False) -> dict:
    """
    Simulates the BB84 Quantum Key Distribution protocol with optional
    intercept-resend eavesdropping (Eve).
    """
    simulator = AerSimulator()
    alice_bits = [random.randint(0, 1) for _ in range(num_bits)]
    alice_bases = [random.choice(["Z", "X"]) for _ in range(num_bits)]
    bob_bases = [random.choice(["Z", "X"]) for _ in range(num_bits)]
    eve_bases = [random.choice(["Z", "X"]) for _ in range(num_bits)]

    bob_results = []

    for i in range(num_bits):
        qc = QuantumCircuit(1, 1)

        # Alice prepares qubit in Z (|0>,|1>) or X (|+>,|->) basis
        if alice_bits[i] == 1:
            qc.x(0)
        if alice_bases[i] == "X":
            qc.h(0)

        # Optional: Eve intercepts, measures in random basis, and resends
        if eavesdropper:
            if eve_bases[i] == "X":
                qc.h(0)
            qc.measure(0, 0)
            eve_bit = int(list(simulator.run(qc, shots=1).result().get_counts().keys())[0])
            qc = QuantumCircuit(1, 1)
            if eve_bit == 1:
                qc.x(0)
            if eve_bases[i] == "X":
                qc.h(0)

        # Bob measures in his chosen basis
        if bob_bases[i] == "X":
            qc.h(0)
        qc.measure(0, 0)

        measured_bit = int(list(simulator.run(qc, shots=1).result().get_counts().keys())[0])
        bob_results.append(measured_bit)

    # Sifting: Keep only bits where Alice and Bob chose the same basis
    sifted_alice = [alice_bits[i] for i in range(num_bits) if alice_bases[i] == bob_bases[i]]
    sifted_bob = [bob_results[i] for i in range(num_bits) if alice_bases[i] == bob_bases[i]]

    errors = sum(1 for a, b in zip(sifted_alice, sifted_bob) if a != b)
    qber = (errors / len(sifted_alice)) if sifted_alice else 0.0

    return {
        "sifted_key_length": len(sifted_alice),
        "qber": round(qber, 3),
        "eavesdropper_detected": qber > 0.11,
        "shared_key_sample": "".join(map(str, sifted_alice[:16])),
    }

if __name__ == "__main__":
    print("BB84 (No Eavesdropper):", run_bb84_protocol(num_bits=64, eavesdropper=False))
    print("BB84 (With Eve Intercepting):", run_bb84_protocol(num_bits=64, eavesdropper=True))
