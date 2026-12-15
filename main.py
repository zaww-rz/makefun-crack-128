"""Crack 128 big numbers: primorial-GCD strip, deterministic Miller-Rabin,
Pollard-Brent rho. Reads /input/<id>.in, writes /output/<id>.out
(stdin/stdout when no /input file, for local sample checks)."""
import os
import sys
from math import gcd, isqrt, prod

# Primes below 1000 and their product. One gcd against the primorial
# strips every prime factor below 1000 in C, instead of 168 Python
# trial divisions per number.
_sieve = bytearray(b"\x01") * 1000
_sieve[0:2] = b"\x00\x00"
for _i in range(2, 32):
    if _sieve[_i]:
        _sieve[_i * _i:1000:_i] = b"\x00" * ((999 - _i * _i) // _i + 1)
PRIMES = [i for i in range(1000) if _sieve[i]]
PRIMORIAL = prod(PRIMES)
del _sieve, _i


def is_prime(n):
    # Invariant: n > 1 and coprime to PRIMORIAL, so no factor below 1000.
    # Below 1009**2 that already forces n prime.
    if n < 1018081:
        return True
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    # Bases 2, 7, 61 decide n < 2**32; the seven bases below decide
    # every n < 2**64 (our n < 2**62), so strong pseudoprimes to small
    # base sets and Carmichael numbers are still caught.
    bases = (2, 7, 61) if n < 4294967296 else (
        2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho(n):
    # Pollard's rho, Brent cycle search, gcd batched every 128 steps.
    # Restart with the next constant if a run collapses to gcd == n
    # (some numbers defeat x**2 + 1 from seed 2) or runs absurdly long.
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        while g == 1 and r <= 1048576:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(128, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 128
            r *= 2
        if g == n:
            # Backtrack one step at a time inside the last batch.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if 1 < g < n:
            return g
        c += 1


def collect(n, out):
    # n is coprime to PRIMORIAL. Append its prime factors (unsorted).
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    root = isqrt(n)
    if root * root == n:
        collect(root, out)
        collect(root, out)
        return
    d = rho(n)
    collect(d, out)
    collect(n // d, out)


_cache = {}


def factor(x):
    original = x
    hit = _cache.get(x)
    if hit is not None:
        return hit
    out = []
    g = gcd(x, PRIMORIAL)
    if g > 1:
        if g % 2 == 0:
            e = (x & -x).bit_length() - 1
            out.extend([2] * e)
            x >>= e
            g //= 2
        for p in PRIMES[1:]:
            if g == 1 or p * p > g:
                break
            if g % p == 0:
                while x % p == 0:
                    out.append(p)
                    x //= p
                g //= p
        if g > 1:
            # What is left of the squarefree gcd is a single prime.
            while x % g == 0:
                out.append(g)
                x //= g
    collect(x, out)
    out.sort()
    result = tuple(out)
    if len(_cache) < 4096:
        _cache[original] = result
    return result


def main():
    in_path = None
    try:
        for name in sorted(os.listdir("/input")):
            if name.endswith(".in"):
                in_path = "/input/" + name
                break
    except OSError:
        pass
    if in_path is None:
        data = sys.stdin.buffer.read()
    else:
        with open(in_path, "rb") as fh:
            data = fh.read()
    nums = list(map(int, data.split()))
    if not nums:
        return
    lines = [" ".join(map(str, factor(x))) for x in nums[1:1 + nums[0]]]
    text = "\n".join(lines) + "\n"
    if in_path is None:
        sys.stdout.write(text)
    else:
        os.makedirs("/output", exist_ok=True)
        out_path = "/output/" + os.path.basename(in_path)[:-3] + ".out"
        with open(out_path, "w") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
