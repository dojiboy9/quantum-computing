from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister, transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator
import math
import numpy as np

np.set_printoptions(precision=3, suppress=True)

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
                print("hi", i, n, bi)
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



def make_balanced_f(n_input):
    n = n_input
    assert n >= 1
    FULL = 2**n
    HALF = 2**(n-1)
    lst = list(range(FULL))
    # random.shuffle(lst)
    
    f_memo = {}
    for i in range(HALF):
        f_memo[lst[i]] = 0
        f_memo[lst[i+HALF]] = 1

    for i in range(FULL):
        print("f(", binary(i,n), ") = ", f_memo[i])

    def f(qc,x,c):
        # Apply the oracle f(x) to the quantum circuit qc and flip the bit c if if f(x) = 1
        # TODO: For now f(x) = 1 iff the highest bit of x is 1
        # for v in range(FULL):
        #     if f_memo[v]:
        qc.x(x[n-1])
        qc.ccx(x[n-1],x[n-2],c)
        qc.x(x[n-1])
        qc.x(x[n-2])
        qc.ccx(x[n-1],x[n-2],c)
        qc.x(x[n-2])

    return f

def make_constant_f1(n_input):
    def f(qc, x, c):
        return qc.x(c)
    return f

def make_constant_f0(n_input):
    def f(qc, x, c):
        return qc.id(c)
    return f

def main() -> None:
    n,f = get_f_from_input()
    print(n,f)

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

    # f is the oracle function
    # f = make_balanced_f(n_input)

    # Run Deutsch-Josza on the |0^n>|1> vector
    qc.x(c)
    qc.h(x)
    qc.h(c)
    f(qc,x,c)
    qc.h(x)
    qc.h(c)

    state = Statevector.from_instruction(qc)
    print(state)

    qc.measure(x, x_reg)
    qc.measure(c, c_reg)
    print(qc.draw())

    # Print the output wave function
    
    
    # Convert the abstract circuit into instructions supported by this backend, and simulate
    simulator = AerSimulator()
    compiled = transpile(qc, simulator)
    job = simulator.run(compiled, shots=1_000)
    result = job.result()
    counts = result.get_counts()
    print(counts)


if __name__ == "__main__":
    main()