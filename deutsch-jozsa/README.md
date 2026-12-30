# Deutsch–Jozsa

Given a function f on n bits that is either constant or balanced, decide which with a single oracle query. [Write-up](https://www.dojideon.com/quantum/deutsch-jozsa)

`deutsch-jozsa.py` reads the oracle as a truth table from stdin (n on the first line, then f(0), ..., f(2^n - 1), one per line) and prints `CONSTANT` or `BALANCED`.

## Running

```
python deutsch-jozsa.py < test-data/d.1.in              # ideal simulator
python deutsch-jozsa.py --fake < test-data/d.1.in       # simulator with a real IBM chip's noise, no account needed
python deutsch-jozsa.py --hardware < test-data/d.1.in   # a real IBM quantum computer (see the top-level README)
```

`gen.py` makes a random constant or balanced oracle:

```
python gen.py 10 balanced | python deutsch-jozsa.py
```

## Tests

`test-data/d.*.in` / `test-data/d.*.out` are test cases, up to n = 12. To run them all:

```
for i in $(seq 1 44); do [ "$(python deutsch-jozsa.py < test-data/d.$i.in)" = "$(cat test-data/d.$i.out)" ] && echo "d.$i ok" || echo "d.$i FAIL"; done
```
