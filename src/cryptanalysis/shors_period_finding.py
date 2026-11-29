import math
from fractions import Fraction
from qiskit import QuantumCircuit
from qiskit.circuit.library import QFT
from qiskit_aer import AerSimulator

def shor_factor_15(shots: int = 1024) -> dict:
    """
    Quantum period-finding circuit for N = 15, base a = 7 (modular exponentiation 7^x mod 15).
    Extracts period r = 4 via Inverse QFT to derive factors gcd(7^(r/2) +/- 1, 15) = {3, 5}.
    """
    n_count = 4  # Counting qubits
    qc = QuantumCircuit(n_count + 4, n_count)

    # Initialize counting qubits in superposition and target register to |1>
    qc.h(range(n_count))
    qc.x(n_count + 3)

    # Controlled modular multiplication U^(2^j) for a = 7 mod 15
    for q in range(n_count):
        power = 2 ** q
        for _ in range(power % 4):
            qc.cswap(q, n_count + 0, n_count + 1)
            qc.cswap(q, n_count + 1, n_count + 2)
            qc.cswap(q, n_count + 2, n_count + 3)
            for idx in range(4):
                qc.cx(q, n_count + idx)

    # Apply Inverse QFT to counting register
    qc.append(QFT(num_qubits=n_count, inverse=True, do_swaps=True), range(n_count))
    qc.measure(range(n_count), range(n_count))

    simulator = AerSimulator()
    transpiled = qc.decompose(reps=3)
    counts = simulator.run(transpiled, shots=shots).result().get_counts()

    # Estimate period r and classical factors from measured phases
    factors_found = set()
    for bitstring in counts:
        phase = int(bitstring, 2) / (2 ** n_count)
        frac = Fraction(phase).limit_denominator(15)
        r = frac.denominator
        if r % 2 == 0 and r > 0:
            guess1 = math.gcd(7 ** (r // 2) - 1, 15)
            guess2 = math.gcd(7 ** (r // 2) + 1, 15)
            for g in (guess1, guess2):
                if 1 < g < 15:
                    factors_found.add(g)

    return {"counts": counts, "recovered_factors": sorted(factors_found)}

if __name__ == "__main__":
    res = shor_factor_15()
    print("Shor Period-Finding Measurement Counts:", res["counts"])
    print("Non-trivial Factors of 15 Recovered:", res["recovered_factors"])
