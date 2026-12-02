#!/usr/bin/env python3

from math import comb

DEFAULT_KS = (1, 3, 5, 10)
INDICATORS = frozenset({"skill-fired"})


def trial_passed(graders, ignore=INDICATORS):
    graded = [g for g in graders if g["name"] not in ignore]
    return bool(graded) and all(g["passed"] for g in graded)


def pass_at_k(n, c, k):
    if k > n:
        return None
    if n - c < k:
        return 1.0
    return 1.0 - comb(n - c, k) / comb(n, k)


def pass_hat_k(n, c, k):
    if k > n:
        return None
    return comb(c, k) / comb(n, k)


def summarize(trials, ks=DEFAULT_KS):
    out = {}
    for k in ks:
        at, hat = [], []
        for results in trials.values():
            n, c = len(results), sum(1 for r in results if r)
            if n < k:
                continue
            at.append(pass_at_k(n, c, k))
            hat.append(pass_hat_k(n, c, k))
        out[k] = {
            "tasks": len(at),
            "pass@k": sum(at) / len(at) if at else None,
            "pass^k": sum(hat) / len(hat) if hat else None,
        }
    return out


def fmt(x):
    return "n/a" if x is None else f"{x:.3f}"


def table(trials, ks=DEFAULT_KS):
    rows = [f"  {'k':6s} {'pass@k':>8s} {'pass^k':>8s}  tasks"]
    for k, v in summarize(trials, ks).items():
        rows.append(f"  {'k=' + str(k):6s} {fmt(v['pass@k']):>8s} {fmt(v['pass^k']):>8s}  {v['tasks']}")
    return "\n".join(rows)
