import math
from fractions import Fraction
from qiskit import QuantumCircuit
from qiskit.circuit.library import QFTGate
from qiskit_aer import AerSimulator

def shor_factor_15(shots: int = 1024) -> dict:
    n_count = 4
    qc = QuantumCircuit(n_count + 4, n_count)
    qc.h(range(n_count))
    qc.x(n_count + 3)

    for q in range(n_count):
        power = 2 ** q
        for _ in range(power % 4):
            qc.cswap(q, n_count + 0, n_count + 1)
            qc.cswap(q, n_count + 1, n_count + 2)
            qc.cswap(q, n_count + 2, n_count + 3)
            for idx in range(4):
                qc.cx(q, n_count + idx)

    qc.append(QFTGate(num_qubits=n_count).inverse(), range(n_count))
    qc.measure(range(n_count), range(n_count))

    simulator = AerSimulator()
    counts = simulator.run(qc.decompose(reps=3), shots=shots).result().get_counts()

    factors_found = set()
    for bitstring in counts:
        phase = int(bitstring, 2) / (2 ** n_count)
        r = Fraction(phase).limit_denominator(15).denominator
        if r % 2 == 0 and r > 0:
            for g in (math.gcd(7 ** (r // 2) - 1, 15), math.gcd(7 ** (r // 2) + 1, 15)):
                if 1 < g < 15:
                    factors_found.add(g)

    return {"counts": counts, "recovered_factors": sorted(factors_found)}
