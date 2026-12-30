"""Generate a random Deutsch-Jozsa oracle as a truth table (same format as the test-data/d.*.in files).

Usage:
    python gen.py N balanced [TERMS] [SEED]
    python gen.py N constant [SEED]

A balanced f is built as f(x) = x_j XOR g(x), where x_j is a random bit and g
is an XOR of TERMS random ANDs of up to 3 of the other bits. Flipping x_j
always flips f, so f is balanced for any g, but it still looks random and its
XOR-of-ANDs form only has about TERMS + 1 terms, so the circuit stays small
enough to run on real hardware even for n = 10 or more.
"""
import random
import sys

def main() -> None:
    n = int(sys.argv[1])
    kind = sys.argv[2]
    assert kind == "balanced" or kind == "constant"
    N = 2**n

    if kind == "constant":
        if len(sys.argv) > 3:
            random.seed(int(sys.argv[3]))
        v = random.randint(0, 1)
        f = [v] * N
    else:
        terms = int(sys.argv[3]) if len(sys.argv) > 3 else 5
        if len(sys.argv) > 4:
            random.seed(int(sys.argv[4]))
        j = random.randrange(n)
        others = [i for i in range(n) if i != j]
        masks = []
        for _ in range(terms):
            if len(others) == 0:
                break
            k = random.randint(1, min(3, len(others)))
            masks.append(sum(1 << i for i in random.sample(others, k)))

        f = []
        for x in range(N):
            fx = x >> j & 1
            for mask in masks:
                if x & mask == mask:
                    fx ^= 1
            f.append(fx)
        assert sum(f) == N // 2

    print(n)
    for fx in f:
        print(fx)

if __name__ == "__main__":
    main()
