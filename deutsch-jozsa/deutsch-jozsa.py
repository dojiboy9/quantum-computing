"""Deutsch-Jozsa algorithm in Qiskit.

Given a function f: {0,1}^n -> {0,1} that is promised to be either constant
(same output everywhere) or balanced (0 on exactly half the inputs), decide
which one it is with a single call to the oracle U_f|x>|c> = |x>|c XOR f(x)>.

The oracle is read from stdin as a truth table: n on the first line, then
f(0), f(1), ..., f(2^n - 1), one per line (see the test-data/d.*.in files). The script
prints CONSTANT or BALANCED.

Usage:
    python deutsch-jozsa.py < test-data/d.1.in              ideal local simulator (default)
    python deutsch-jozsa.py --fake < test-data/d.1.in       local simulator with the noise of a real IBM chip (FakeKingston)
    python deutsch-jozsa.py --hardware < test-data/d.1.in   real IBM quantum computer (needs a saved IBM Quantum account)

Options:
    --shots N         number of runs (default 1 on the ideal simulator, 1000 otherwise)
    --backend NAME    with --hardware, use this chip instead of the least busy one

Write-up: https://www.dojideon.com/quantum/deutsch-jozsa
"""

from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit.quantum_info import Statevector
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime import SamplerV2 as Sampler
import argparse
import math
import sys
import numpy as np

np.set_printoptions(precision=1, suppress=True)

import random

def binary(x, n):
    """Return x as an n-character binary string, most significant bit first (binary(3, 4) == "0011")."""
    ans = ""
    for i in range(n):
        ans += chr(x%2 + ord('0'))
        x >>= 1
    return ans[::-1]

def get_f_from_input():
    """Read a truth table from stdin and build U_f as an XOR of ANDs.

    Splitting on bit j, f = f_0 XOR (x_j AND f_0) XOR (x_j AND f_1)
                          = f_0 XOR (x_j AND (f_0 XOR f_1)).
    Doing this for every bit writes f as an XOR of terms, where each term is
    an AND of some subset of the bits (the algebraic normal form). Since the
    terms are XORed, each one is a single gate on c: the empty term is an X,
    a single bit is a CX, and a term with k bits is a k-controlled X.

    Constant 1 becomes one X gate and parity becomes n CX gates, instead of
    one n-controlled X per 1 in the truth table. A random f still needs about
    2^(n-1) terms.
    """
    n = int(input())
    f_memo = {}
    N = 2**n
    for i in range(N):
        f_memo[i] = int(input())
        assert f_memo[i] == 1 or f_memo[i] == 0

    # anf[mask] = 1 if the AND of the bits in mask is one of the XORed terms
    anf = [f_memo[i] for i in range(N)]
    for j in range(n):
        for mask in range(N):
            if mask >> j & 1:
                anf[mask] ^= anf[mask ^ (1 << j)]

    def f(qc,x,c):
        for mask in range(N):
            if anf[mask]:
                controls = [x[j] for j in range(n) if mask >> j & 1]
                if len(controls) == 0:
                    qc.x(c)
                elif len(controls) == 1:
                    qc.cx(controls[0], c)
                else:
                    qc.mcx(controls, c)

    return n, f

def parse_args():
    """Parse the command-line flags that choose where to run (see the usage at the top of the file)."""
    p = argparse.ArgumentParser(description="Deutsch-Jozsa on a simulator or on IBM hardware. Oracle is read from stdin.")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--fake", action="store_true", help="noisy local simulator modeled on a real IBM chip")
    mode.add_argument("--hardware", action="store_true", help="run on a real IBM quantum computer")
    p.add_argument("--shots", type=int, default=None)
    p.add_argument("--backend", default=None, help="with --hardware: backend name, e.g. ibm_torino")
    return p.parse_args()

def get_backend(args):
    """Return the backend to run on: the ideal AerSimulator, a noisy simulator
    modeled on IBM Kingston (--fake), or a real IBM quantum computer (--hardware)."""
    if args.hardware:
        from qiskit_ibm_runtime import QiskitRuntimeService
        service = QiskitRuntimeService()  # uses the account saved with save_account
        if args.backend:
            return service.backend(args.backend)
        return service.least_busy(operational=True, simulator=False)
    if args.fake:
        from qiskit_ibm_runtime.fake_provider import FakeKingston
        return AerSimulator.from_backend(FakeKingston())
    return AerSimulator()

def main() -> None:
    """Build the Deutsch-Jozsa circuit for the oracle on stdin, run it, and print CONSTANT or BALANCED."""
    args = parse_args()
    shots = args.shots or (1 if not (args.fake or args.hardware) else 1000)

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
    
    # Convert the abstract circuit into instructions supported by this backend (its native gates and qubit wiring)
    backend = get_backend(args)
    pm = generate_preset_pass_manager(backend=backend, optimization_level=1)
    compiled = pm.run(qc)

    # Run it. Diagnostics go to stderr so stdout is just the answer (matches the .out files)
    sampler = Sampler(mode=backend)
    job = sampler.run([compiled], shots=shots)
    if args.hardware:
        print(f"backend: {backend.name}, job id: {job.job_id()} (waiting in queue...)", file=sys.stderr)
    result = job.result()

    # Only look at the input qubits: CONSTANT means we measured |0^n>.
    # On noisy hardware that won't happen on every shot, so take the majority.
    counts = result[0].data.x_reg.get_counts()
    zeros = counts.get(binary(0,n), 0)
    if args.fake or args.hardware:
        print(f"depth after transpile: {compiled.depth()}, |0^n> in {zeros}/{shots} shots", file=sys.stderr)
    answer = "CONSTANT" if zeros > shots / 2 else "BALANCED"
    print(answer)


if __name__ == "__main__":
    main()