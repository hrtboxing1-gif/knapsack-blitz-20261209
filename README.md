# 0/1 Knapsack Blitz solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/hrtboxing1-gif/knapsack-blitz-20261209/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/hrtboxing1-gif/knapsack-blitz-20261209/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the make.fun bounty
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
($2, free entry).

A Python 3.13 program (standard library only, no network) that solves a
batch of exact 0/1 knapsack instances. The harness runs it as
`python3.13 main.py`; it reads the batch from the single file in
`/input` (`/input/<id>.in`) and writes one answer per case to
`/output/<id>.out`. When `/input` is absent it falls back to reading
stdin and writing stdout, so it can also be run by hand.

## Input format

```
T
N W
weight value
... (N lines per case)
```

## Method

Per case, with n = usable items (weight <= W, value > 0):

- total usable weight <= W: every usable item fits, answer is the sum
  of values;
- n <= 30: meet in the middle (split enumeration, Pareto pruning,
  binary search);
- n * W small: capacity DP, one-dimensional, slice/list-comprehension
  based (C-speed inner loop);
- n * total value small: value DP (minimum weight per value);
- otherwise: exact Pareto-frontier DP (safety net).

Every case is solved exactly; no heuristics or approximations.

## Files

- `main.py` — the solver
- `LICENSE` — MIT
