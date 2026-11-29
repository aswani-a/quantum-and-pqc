"""
Shor's Quantum Period-Finding Algorithm (Qiskit 2.x)
===================================================
Factors N = 15 by finding the multiplicative order r of a coprime base a mod 15
(where a^r ≡ 1 mod 15) using Quantum Phase Estimation / Inverse QFT, followed by
classical continued-fraction expansion and Euclidean GCD: gcd(a^(r/2) ± 1, 15).
"""
import math
from fractions import Fraction
import matplotlib
matplotlib.use("Agg")
from qiskit import QuantumCircuit
from qiskit.circuit.library import QFTGate
from qiskit_aer import AerSimulator

VALID_BASES_MOD_15 = {2, 4, 7, 8, 11, 13}

def _c_amod15(a: int, power: int) -> QuantumCircuit:
    """Controlled modular multiplication by a^(2^power) mod 15 on 4 target qubits."""
    if a not in VALID_BASES_MOD_15:
        raise ValueError(f"Base a={a} must be coprime to 15: {sorted(VALID_BASES_MOD_15)}")

    U = QuantumCircuit(4)
    for _ in range(power):
        if a in (2, 13):
            U.swap(2, 3)
            U.swap(1, 2)
            U.swap(0, 1)
        if a in (7, 8):
            U.swap(0, 1)
            U.swap(1, 2)
            U.swap(2, 3)
        if a in (4, 11):
            U.swap(1, 3)
            U.swap(0, 2)
        if a in (7, 11, 13):
            for q in range(4):
                U.x(q)

    gate = U.to_gate()
    gate.name = f"{a}^{power} mod 15"
    return gate.control()

def build_shor_circuit(a: int = 7, n_count: int = 8) -> QuantumCircuit:
    """Constructs the full quantum order-finding circuit for f(x) = a^x mod 15."""
    qc = QuantumCircuit(n_count + 4, n_count)
    qc.h(range(n_count))
    qc.x(n_count)  # Initialize target register to |0001> = |1>

    for q in range(n_count):
        qc.append(_c_amod15(a, 2 ** q), [q] + [i + n_count for i in range(4)])

    qc.append(QFTGate(num_qubits=n_count).inverse(), range(n_count))
    qc.measure(range(n_count), range(n_count))
    return qc

def shor_factor_15(a: int = 7, n_count: int = 8, shots: int = 1024, save_diagram_path: str = None) -> dict:
    """Executes Shor's circuit and extracts non-trivial factors of 15 via continued fractions."""
    qc = build_shor_circuit(a=a, n_count=n_count)
    if save_diagram_path:
        fig = qc.draw(output="mpl", fold=-1)
        fig.savefig(save_diagram_path, dpi=300, bbox_inches="tight")

    simulator = AerSimulator()
    counts = simulator.run(qc.decompose(reps=3), shots=shots).result().get_counts()

    periods_found = set()
    factors_found = set()
    for bitstring in counts:
        phase = int(bitstring, 2) / (2 ** n_count)
        frac = Fraction(phase).limit_denominator(15)
        r = frac.denominator
        if r > 0:
            periods_found.add(r)
        if r % 2 == 0 and r > 0:
            for guess in (math.gcd(a ** (r // 2) - 1, 15), math.gcd(a ** (r // 2) + 1, 15)):
                if 1 < guess < 15:
                    factors_found.add(guess)

    return {
        "base_a": a,
        "periods_observed": sorted(periods_found),
        "recovered_factors": sorted(factors_found),
        "counts": counts,
    }

if __name__ == "__main__":
    result = shor_factor_15(a=7, save_diagram_path="results/shor_circuit.png")
    print(f"Shor's Algorithm (a={result['base_a']}, N=15) -> Periods: {result['periods_observed']}, Factors: {result['recovered_factors']}")
