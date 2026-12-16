# Crack 128 Big Numbers — primorial-GCD + Miller-Rabin + Pollard-Brent factorer

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/zaww-rz/makefun-crack-128/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/zaww-rz/makefun-crack-128/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Entry for the make.fun bounty
[Crack 128 Big Numbers: Fastest Python Factorer](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb):
factor up to 128 integers below 2^62, every hidden case under 0.75 s,
lowest CPU time wins.

## Method

`main.py` (standard library only) reads `/input/<id>.in` and writes
`/output/<id>.out` (stdin/stdout when run locally):

1. **Primorial-GCD strip** — one `gcd` against the product of all primes
   below 1000 removes every small prime factor in C, instead of 168
   Python trial divisions per number.
2. **Deterministic Miller-Rabin** — bases 2, 7, 61 below 2^32 and the
   seven bases known to decide every n < 2^64 above that, so strong
   pseudoprimes to small base sets and Carmichael numbers are caught.
3. **Pollard-Brent rho** — Brent cycle search with the gcd batched every
   128 steps, backtracking inside the final batch, and a restart with
   the next polynomial constant when a run collapses (some numbers
   defeat x^2 + 1 from seed 2). Perfect squares are split by `isqrt`
   first, and results are cached for repeated inputs.

## Verify

```bash
python3 test_main.py   # sample + edge cases + differential fuzz vs brute force
printf "3\n360\n999999937\n1000000016000000063\n" | python3 main.py
# 2 2 2 3 3 5
# 999999937
# 1000000007 1000000009
```

Local timings (median of 3 subprocess runs, startup included):
128-number hidden-like mix ≈ 132 ms; 128 primes near 2^62 ≈ 43 ms;
128 prime squares (p ≈ 2^31) ≈ 35 ms.
