"""Sample, edge cases, and differential fuzz vs a brute-force oracle."""
import random
import subprocess
import sys

from main import factor


def oracle(n):
    out = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        out.append(n)
    return tuple(out)


def check(n, expected=None):
    got = factor(n)
    want = oracle(n) if expected is None else tuple(expected)
    assert got == want, (n, got, want)
    product = 1
    for p in got:
        product *= p
    assert product == n and list(got) == sorted(got)


# Public sample, through the real stdin/stdout path.
proc = subprocess.run(
    [sys.executable, "main.py"], input="3\n360\n999999937\n"
    "1000000016000000063\n", capture_output=True, text=True)
assert proc.stdout == "2 2 2 3 3 5\n999999937\n1000000007 1000000009\n"

# Edge numbers named in the bounty rules.
check(2, [2])
check(3, [3])
check(4, [2, 2])
check(2**62 - 1, [3, 715827883, 2147483647])
check(2**62 - 57, [2**62 - 57])          # largest prime below 2**62
check(2**61 - 1, [2**61 - 1])            # Mersenne prime
check(2**61, [2] * 61)
check(3**39, [3] * 39)
check(999999937**2, [999999937] * 2)     # large prime square
check(2047, [23, 89])                    # strong pseudoprime, base 2
check(3215031751, [151, 751, 28351])     # pseudoprime, bases 2,3,5,7
check(561, [3, 11, 17])                  # Carmichael number
check(1001, [7, 11, 13])
check(4294967297, [641, 6700417])        # Fermat number F5
check(2789 * 1277, [1277, 2789])         # defeats rho x**2+1 from 2
check(1000000007 * 1000000009, [1000000007, 1000000009])

# Differential fuzz: every n in a range, then random small/medium n.
for n in range(2, 3000):
    check(n)
rng = random.Random(20261215)
for _ in range(3000):
    check(rng.randrange(2, 10**7))
for _ in range(500):
    check(rng.randrange(2, 10**12) if rng.random() < 0.5
          else rng.randrange(2, 10**6) ** 2)

print("all tests passed")
