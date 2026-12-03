#!/usr/bin/env python3
"""Write evals/baseline.json: per model, skill, scenario and arm, the passes,
trial count and mean cost. Later run folders replace a scenario arm's trials
whole. Only scenarios still in the repo are kept."""

import argparse
import json
from pathlib import Path

from run_scenarios import discover

REPO = Path(__file__).resolve().parents[2]


def summarize(roots, keep=None):
    picked = {}
    for root in roots:
        found = {}
        for path in sorted(Path(root).glob("*/*/*/*/trial*/result.json")):
            r = json.loads(path.read_text())
            if r.get("error") or r.get("touched_settings"):
                continue
            if keep is not None and (r["skill"], r["scenario"]) not in keep:
                continue
            found.setdefault((r["model"], r["skill"], r["scenario"], r["arm"]), []).append(r)
        picked.update(found)
    out = {}
    for (model, skill, scenario, arm), trials in sorted(picked.items()):
        costs = [t.get("cost") or 0 for t in trials]
        out.setdefault(model, {}).setdefault(skill, {}).setdefault(scenario, {})[arm] = {
            "passed": sum(1 for t in trials if t["passed"]),
            "trials": len(trials),
            "meanCost": round(sum(costs) / len(costs), 3),
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+", type=Path, help="run folders, oldest first")
    ap.add_argument("--out", type=Path, default=REPO / "evals" / "baseline.json")
    args = ap.parse_args()
    keep = {(s["skill"], s["data"]["name"]) for s in discover(None, None)}
    args.out.write_text(json.dumps(summarize(args.runs, keep), indent=2) + "\n")


if __name__ == "__main__":
    main()
