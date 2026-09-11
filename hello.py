from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator
import math
import numpy as np
from qiskit.circuit.library import QFT

np.set_printoptions(precision=3, suppress=True)

def qft(qc, a, b):
    # Do qft on bits [a..b] including bits a and b
    n = b-a+1
    assert n >= 1
    if n == 1: qc.h(a)
    else:
        qc.h(b)
        for i in range(a,b):
            theta_i = 2 * math.pi / math.pow(2,n - (i-a))
            print(a,b,i,theta_i)
            qc.cp(theta_i, i, b)
        for i in range(b,a,-1):
            print(a,b,i)
            qc.swap(i,i-1)
        qft(qc,a+1,b)

def main() -> None:
    # Two quantum bits and two classical output bits.
    n = 8

    # do it my way
    qc = QuantumCircuit(n, n)
    qc.x(7)
    qc.x(4)
    qc.x(3)
    qft(qc,0,n-1)
    state = Statevector.from_instruction(qc)
    print(qc.draw())
    # print (16 * state.data)
    print (math.pow(2,n/2) * state.data)

    # do it built in
    qc = QuantumCircuit(n, n)
    qc.x(7)
    qc.x(4)
    qc.x(3)

    #qft_circ = QFT(n)          # 4-qubit QFT
    #iqft = QFT(n, inverse=True)

    qc.append(QFT(n), range(n))
    #qft(qc,0,n-1)
    state2 = Statevector.from_instruction(qc)

    print(qc.draw())

    #print(state)
    #print(state.draw(output="text"))
    #print(state.draw())
    #print(state.to_dict())
    print (math.pow(2,n/2) * state2.data)

    fidelity = abs(np.vdot(state, state2))**2

    # diff = (state-state2) * (state-state2)
    print(fidelity)
    assert abs(fidelity - 1) <= 0.0000001


    return

    # Construct the Bell state:
    # (|00> + |11>) / sqrt(2)
    qc.h(0)
    qc.cx(0, 1)

    state = Statevector.from_instruction(qc)

    print(state)

    print(qc.draw())


    # Copy measurement outcomes into classical bits.
    qc.measure([0, 1], [0, 1])

    simulator = AerSimulator()

    # Convert the abstract circuit into instructions supported by this backend.
    compiled = transpile(qc, simulator)

    job = simulator.run(compiled, shots=1_000)
    result = job.result()
    counts = result.get_counts()

    print(counts)


if __name__ == "__main__":
    main()