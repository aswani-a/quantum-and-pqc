import random
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

def run_bb84_protocol(
    num_bits: int = 128,
    eavesdropper: bool = False,
    qber_threshold: float = 0.11,
    seed: int | None = None,
) -> dict:
    """
    Educational simulation of BB84 quantum key distribution with optional
    intercept-resend eavesdropping (Eve). Uses seeded Python RNG and
    seeded Qiskit Aer measurements for reproducible simulation.
    """
    if num_bits < 1:
        raise ValueError("num_bits must be >= 1")

    rng = random.Random(seed)
    alice_bits = [rng.randint(0, 1) for _ in range(num_bits)]
    alice_bases = [rng.choice(["Z", "X"]) for _ in range(num_bits)]
    bob_bases = [rng.choice(["Z", "X"]) for _ in range(num_bits)]
    eve_bases = [rng.choice(["Z", "X"]) for _ in range(num_bits)] if eavesdropper else None

    simulator = AerSimulator()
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
            eve_seed = rng.randint(0, 2**31 - 1) if seed is not None else None
            eve_bit = int(next(iter(simulator.run(qc, shots=1, seed_simulator=eve_seed).result().get_counts())))
            qc = QuantumCircuit(1, 1)
            if eve_bit == 1:
                qc.x(0)
            if eve_bases[i] == "X":
                qc.h(0)

        if bob_bases[i] == "X":
            qc.h(0)
        qc.measure(0, 0)
        bob_seed = rng.randint(0, 2**31 - 1) if seed is not None else None
        measured = int(next(iter(simulator.run(qc, shots=1, seed_simulator=bob_seed).result().get_counts())))
        bob_results.append(measured)

    sifted_alice = [alice_bits[i] for i in range(num_bits) if alice_bases[i] == bob_bases[i]]
    sifted_bob = [bob_results[i] for i in range(num_bits) if alice_bases[i] == bob_bases[i]]

    if not sifted_alice:
        return {
            "num_bits": num_bits,
            "sifted_length": 0,
            "qber": 0.0,
            "eavesdropper_detected": False,
        }

    errors = sum(a != b for a, b in zip(sifted_alice, sifted_bob))
    qber = errors / len(sifted_alice)
    return {
        "num_bits": num_bits,
        "sifted_length": len(sifted_alice),
        "qber": round(qber, 4),
        "eavesdropper_detected": qber > qber_threshold,
    }
