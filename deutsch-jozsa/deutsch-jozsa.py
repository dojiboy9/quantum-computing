from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister, transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator
import math
import numpy as np

np.set_printoptions(precision=1, suppress=True)

import random

def binary(x, n):
    ans = ""
    for i in range(n):
        ans += chr(x%2 + ord('0'))
        x >>= 1
    return ans[::-1]

def get_f_from_input():
    # return n, f from input
    n = int(input())
    f_memo = {}
    N = 2**n
    for i in range(N):
        f_memo[i] = int(input())
        assert f_memo[i] == 1 or f_memo[i] == 0

    def f(qc,x,c):
        for i in range(N):
            if f_memo[i]:
                bi = binary(i,n)
                assert len(bi) == n
                for j in range(n):
                    bit_j = bi[n-1-j]
                    assert bit_j == '1' or bit_j == '0'
                    if bit_j == '0':
                        qc.x(j)

                qc.mcx(x,c)

                for j in range(n):
                    bit_j = bi[n-1-j]
                    assert bit_j == '1' or bit_j == '0'
                    if bit_j == '0':
                        qc.x(j)

    return n, f

def main() -> None:
    # n is num_inputs, f is the oracle function
    n,f = get_f_from_input()

    ## Setup the registers
    # num_inputs = input qubits, 1 output qubit
    n_input = n
    x = QuantumRegister(n_input, "x")
    x_reg = ClassicalRegister(n_input, "x_reg")

    n_output = 1
    c = QuantumRegister(1,"c")    
    c_reg = ClassicalRegister(1,"c_reg")

    ## Create the quantum circuit
    qc = QuantumCircuit(x, c, x_reg, c_reg)

    # Run Deutsch-Josza on the |0^n>|1> vector
    qc.x(c)
    qc.h(x)
    qc.h(c)
    f(qc,x,c)
    qc.h(x)
    qc.h(c)

    # Measure the output
    qc.measure(x, x_reg)
    qc.measure(c, c_reg)
    
    # Convert the abstract circuit into instructions supported by this backend, and simulate
    simulator = AerSimulator()
    compiled = transpile(qc, simulator)
    job = simulator.run(compiled, shots=1)
    result = job.result()
    counts = result.get_counts()
    key = "1 " + binary(0,n)
    answer = "CONSTANT" if key in counts and counts[key] > 0 else "BALANCED"
    print(answer)


if __name__ == "__main__":
    main()