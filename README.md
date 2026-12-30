# quantum-computing

My Qiskit code for the quantum algorithms I'm studying. The write-ups (problem, ideas, proofs) are on [dojideon.com/quantum](https://www.dojideon.com/quantum).

## Contents

| Folder / file | Algorithm | Write-up |
|---|---|---|
| [`deutsch-jozsa/`](deutsch-jozsa/) | Deutsch–Jozsa | [link](https://www.dojideon.com/quantum/deutsch-jozsa) |
| [`qft/`](qft/) | Quantum Fourier transform (built by hand, compared with Qiskit's) | |

There's one folder per problem, with the Python code, a README on how to run it, and a `test-data/` folder when there are test cases.

## Setup

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running on real IBM hardware

Some programs take a `--hardware` flag to run on a real IBM quantum computer. This needs an [IBM Quantum Platform](https://quantum.cloud.ibm.com) account (the free Open plan works). Save your API key and instance once:

```python
from qiskit_ibm_runtime import QiskitRuntimeService
QiskitRuntimeService.save_account(channel="ibm_quantum_platform", token="<API key>", instance="<instance CRN>", set_as_default=True)
```
