# quantum-computing

My Qiskit code for the quantum algorithms I'm studying. The write-ups (problem, ideas, proofs) are on [dojideon.com/quantum](https://www.dojideon.com/quantum).

## Setup

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## What's here

- `deutsch-jozsa/`: Deutsch–Jozsa. Reads an oracle as a truth table from stdin and prints `CONSTANT` or `BALANCED`. The `d.*.in` / `d.*.out` files are test cases. [Write-up](https://www.dojideon.com/quantum/deutsch-jozsa)
- `deutsch-jozsa/gen.py`: makes a random constant or balanced oracle, e.g. `python gen.py 10 balanced | python deutsch-jozsa.py`.
- `qft.py`: the quantum Fourier transform, built by hand and compared with Qiskit's.

## Running Deutsch–Jozsa

```
cd deutsch-jozsa
python deutsch-jozsa.py < d.1.in              # ideal simulator
python deutsch-jozsa.py --fake < d.1.in       # simulator with a real IBM chip's noise, no account needed
python deutsch-jozsa.py --hardware < d.1.in   # a real IBM quantum computer
```

`--hardware` needs an [IBM Quantum Platform](https://quantum.cloud.ibm.com) account (the free Open plan works). Save your API key and instance once:

```python
from qiskit_ibm_runtime import QiskitRuntimeService
QiskitRuntimeService.save_account(channel="ibm_quantum_platform", token="<API key>", instance="<instance CRN>", set_as_default=True)
```

To run all the tests:

```
for i in $(seq 1 44); do [ "$(python deutsch-jozsa.py < d.$i.in)" = "$(cat d.$i.out)" ] && echo "d.$i ok" || echo "d.$i FAIL"; done
```
