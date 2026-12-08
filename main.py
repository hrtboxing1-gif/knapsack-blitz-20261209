#!/usr/bin/env python3
"""Exact 0/1 knapsack solver (Python 3.13, standard library only).

Reads a batch of cases from the single file in /input (per the make.fun
program/v1 harness: /input/<id>.in) and writes one answer per case to
/output/<id>.out.  Falls back to stdin/stdout when /input is absent, so
the program can also be run and tested locally by hand.

Input format: first integer T, then per case N and W, then N lines of
"weight value".  Every answer is the exact optimal total value.

Method choice per case (n = usable items, i.e. weight <= W and value > 0):
  * total weight <= W ......... every usable item fits: sum of values
  * n <= 30 ................... meet in the middle
  * n * W small ............... capacity DP (1-D, slice/map based)
  * n * total value small ..... value DP (min weight per value)
  * otherwise ................. Pareto-frontier DP (exact safety net)

The capacity/value DPs use C-level map/max/min over list slices instead
of explicit Python loops, which is several times faster in CPython.
"""

import os
import sys
from bisect import bisect_right
from itertools import repeat
from operator import add as _add

INF = 1 << 62


def solve_capacity(items, W):
    """DP over capacity: dp[c] = best value with capacity exactly c."""
    dp = [0] * (W + 1)
    for wt, val in items:
        if wt > W:
            continue
        # dp[wt+i] = max(dp[wt+i], dp[i] + val) for i in 0..W-wt.
        # The slices are copies, so the right-hand side is fully evaluated
        # before the assignment lands.  A list comprehension beats
        # map(max, ...) here (no per-element function call).
        dp[wt:] = [a if a >= b else b
                   for a, b in zip(dp[wt:], map(_add, dp, repeat(val)))]
    return dp[W]


def solve_value(items, W, sum_v):
    """DP over value: dp[v] = min weight achieving exactly value v."""
    dp = [INF] * (sum_v + 1)
    dp[0] = 0
    for wt, val in items:
        if val == 0:
            continue
        dp[val:] = [a if a <= b else b
                    for a, b in zip(dp[val:], map(_add, dp, repeat(wt)))]
    for v in range(sum_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _enum_half(part, W):
    """All (weight, value) subset sums of part with weight <= W,
    pruned to the Pareto frontier (sorted by weight, values strictly
    increasing)."""
    pts = [(0, 0)]
    for wt, val in part:
        pts += [(w + wt, v + val) for w, v in pts if w + wt <= W]
    pts.sort()
    pruned = []
    best = -1
    for w, v in pts:
        if v > best:
            best = v
            pruned.append((w, v))
    return pruned


def solve_mitm(items, W):
    """Meet in the middle for n <= 30."""
    h = len(items) // 2
    left = _enum_half(items[:h], W)
    right = _enum_half(items[h:], W)
    rw = [w for w, _ in right]
    rv = [v for _, v in right]
    best = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > best:
                best = tot
    return best


def solve_pareto(items, W):
    """Exact Pareto-frontier DP (safety net if no bound above applies)."""
    frontier = [(0, 0)]
    for wt, val in items:
        cands = [(w + wt, v + val) for w, v in frontier if w + wt <= W]
        if not cands:
            continue
        merged = sorted(frontier + cands)
        new = []
        best = -1
        for w, v in merged:
            if v > best:
                best = v
                new.append((w, v))
        frontier = new
    return frontier[-1][1]


def solve_case(items, W):
    if W <= 0 or not items:
        return 0
    usable = []
    tot_w = 0
    tot_v = 0
    for w, v in items:
        if w <= W and v > 0:
            usable.append((w, v))
            tot_w += w
            tot_v += v
    if not usable:
        return 0
    if tot_w <= W:
        return tot_v
    n = len(usable)
    cap_cost = n * W
    val_cost = n * tot_v
    if n <= 30:
        mitm_cost = (1 << (n // 2)) * 4
        if mitm_cost <= cap_cost and mitm_cost <= val_cost:
            return solve_mitm(usable, W)
    if cap_cost <= val_cost:
        if cap_cost <= 2000000:
            return solve_capacity(usable, W)
        if val_cost <= 2000000:
            return solve_value(usable, W, tot_v)
        return solve_pareto(usable, W)
    if val_cost <= 2000000:
        return solve_value(usable, W, tot_v)
    if cap_cost <= 2000000:
        return solve_capacity(usable, W)
    return solve_pareto(usable, W)


def main():
    in_path = None
    out_path = None
    try:
        names = os.listdir("/input")
        names = sorted(n for n in names if n.endswith(".in")) or sorted(names)
        if names:
            in_path = os.path.join("/input", names[0])
            base = names[0][:-3] if names[0].endswith(".in") else names[0]
            out_path = os.path.join("/output", base + ".out")
    except OSError:
        in_path = None
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
    else:
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    if not nums:
        answers = []
    else:
        t = nums[0]
        pos = 1
        answers = []
        for _ in range(t):
            if pos + 1 >= len(nums):
                break
            n = nums[pos]
            W = nums[pos + 1]
            pos += 2
            items = []
            for _ in range(n):
                items.append((nums[pos], nums[pos + 1]))
                pos += 2
            answers.append(str(solve_case(items, W)))
    out = "\n".join(answers)
    if answers:
        out += "\n"
    if out_path is not None:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w") as f:
            f.write(out)
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
