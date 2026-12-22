#!/usr/bin/env python3

import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from passk import table

REPO = Path(__file__).resolve().parents[2]
SKILLS = REPO / "skills"
DEFAULT_OUT = REPO / "evals" / ".runs" / "scenarios"
DEFAULT_MODEL = "claude-sonnet-5-5"
READ_ONLY_BLOCK = ["Bash", "Edit", "Write", "NotebookEdit", "WebFetch", "WebSearch"]
HOME_SETTINGS_BLOCK = ["Read(~/.bosi-skills/**)", "Glob(~/.bosi-skills/**)", "Grep(~/.bosi-skills/**)",
                       "Bash(gh:*)"]
AGENT_NOTE = ("The sub-agent tool, Agent, is deferred in this session. Load it with ToolSearch, "
              "query \"select:Agent\", before the first time a task calls for a sub-agent.")
TOKEN_VARS = {"CLAUDECODE", "GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN"}


def discover(skills, name_filter):
    found = []
    for path in sorted(SKILLS.glob("*/*/evals/scenario-*.json")):
        skill_dir = path.parent.parent
        if skills and skill_dir.name not in skills:
            continue
        data = json.loads(path.read_text())
        if name_filter and name_filter not in data["name"]:
            continue
        found.append({"skill": skill_dir.name, "skill_dir": skill_dir, "path": path, "data": data})
    return found


def substitute(text, values):
    for key, value in values.items():
        text = text.replace("{" + key + "}", value)
    return text


def arm_prompt(prompt, skill, arm, namespace=None):
    slash = f"/{skill}"
    invoked = prompt.startswith(slash + " ") or prompt == slash
    body = prompt[len(slash):].lstrip() if invoked else prompt
    if arm != "with":
        return " " + body if body.startswith("-") else body
    if namespace:
        return f"/{namespace}:{skill} {body}"
    return prompt if invoked else f"{slash} {prompt}"


def scoped(assertion, text):
    marker = assertion.get("before")
    if marker:
        lines = text.splitlines()
        cut = next((i for i, line in enumerate(lines) if line.strip() == marker), len(lines))
        text = "\n".join(lines[:cut])
    return text


def fold(assertion, value):
    return value.lower() if assertion.get("ignore_case") else value


def check(assertion, text, sandbox, values, calls=()):
    kind = assertion["type"]
    text = fold(assertion, scoped(assertion, text))
    assertion = {**assertion, **{k: fold(assertion, assertion[k]) for k in ("value",) if k in assertion}}
    if "values" in assertion:
        assertion["values"] = [fold(assertion, v) for v in assertion["values"]]
    if kind == "contains":
        return assertion["value"] in text
    if kind == "contains_any":
        return any(v in text for v in assertion["values"])
    if kind == "not_contains":
        return assertion["value"] not in text
    if kind == "not_contains_any":
        return not any(v in text for v in assertion["values"])
    if kind == "file_exists":
        return (sandbox / substitute(assertion["value"], values)).exists()
    if kind == "shell":
        proc = subprocess.run(["bash", "-c", substitute(assertion["command"], values)],
                              cwd=sandbox, capture_output=True, text=True, env=run_env(sandbox))
        out = proc.stdout
        return (proc.returncode == 0
                and ("contains" not in assertion or assertion["contains"] in out)
                and ("not_contains" not in assertion or assertion["not_contains"] not in out))
    if kind == "tool_called":
        hits = sum(1 for c in calls if c["name"] == assertion["value"] and not c["error"])
        return hits >= assertion.get("min", 1)
    raise ValueError(f"unknown assertion type: {kind}")


def grade(sc, text, sandbox, values, calls=()):
    return [
        {"description": a.get("description", a["type"]), "type": a["type"],
         "passed": check(a, text, sandbox, values, calls)}
        for a in sc["assertions"]
    ]


def run_env(sandbox, sc=None):
    env = {k: v for k, v in os.environ.items() if k not in TOKEN_VARS}
    env["GH_CONFIG_DIR"] = f"{sandbox}/.gh-config"
    dirs = [str(sandbox / d) for d in (sc or {}).get("path", [])]
    if dirs:
        env["PATH"] = ":".join(dirs + [env.get("PATH", "")])
    return env


def guard_home_settings(sandbox):
    path = sandbox / ".claude" / "settings.json"
    settings = json.loads(path.read_text()) if path.exists() else {}
    guard = path.parent / "home_settings_guard.py"
    guard.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(Path(__file__).resolve().with_name("home_settings_guard.py"), guard)
    repo = Path(__file__).resolve().parents[2]
    hook = {"type": "command", "command": f"python3 -I {guard} {repo}"}
    settings.setdefault("hooks", {}).setdefault("PreToolUse", []).append({"matcher": "*", "hooks": [hook]})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2))


def run_setup(sc, sandbox, values):
    for step in sc.get("setup", []):
        proc = subprocess.run(["bash", "-c", substitute(step, values)], cwd=sandbox,
                              capture_output=True, text=True, env=run_env(sandbox, sc))
        if proc.returncode != 0:
            raise RuntimeError(f"setup step failed: {step}\n{proc.stderr}")


def seed(sc, sandbox, values):
    for name, body in sc.get("seed_files", {}).items():
        target = sandbox / substitute(name, values)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(substitute(body, values))


def install_skill(skill_dir, sandbox):
    shutil.copytree(
        skill_dir,
        sandbox / ".claude" / "skills" / skill_dir.name,
        ignore=shutil.ignore_patterns("evals", "__pycache__"),
    )


PLUGIN = "bosi"


def install_tree(skills_root, sandbox):
    plugin = sandbox / ".bosi-plugin"
    shutil.copytree(skills_root, plugin / "skills", ignore=shutil.ignore_patterns("evals", "__pycache__"))
    paths = sorted(f"./{p.parent.relative_to(plugin).as_posix()}" for p in (plugin / "skills").glob("*/*/SKILL.md"))
    (plugin / ".claude-plugin").mkdir()
    (plugin / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": PLUGIN, "version": "0.0.0", "skills": paths}))
    return plugin


def command(sc, prompt, model, plugin_dir=None):
    cmd = [
        "claude", "-p", prompt,
        "--setting-sources", "project",
        "--strict-mcp-config",
        "--model", model,
        "--output-format", "stream-json",
        "--verbose",
        "--no-session-persistence",
    ]
    if plugin_dir:
        cmd += ["--plugin-dir", str(plugin_dir)]
    if "Agent" in sc.get("allow_tools", []):
        cmd += ["--append-system-prompt", AGENT_NOTE]
    if sc.get("allow_tools"):
        cmd += ["--allowed-tools", *sc["allow_tools"]]
        cmd += ["--disallowed-tools", *HOME_SETTINGS_BLOCK]
    else:
        cmd += ["--disallowed-tools", *READ_ONLY_BLOCK, *HOME_SETTINGS_BLOCK]
    return cmd


def events(lines):
    for line in lines:
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(ev, dict):
            yield ev


def tool_calls(lines):
    calls, by_id = [], {}
    for ev in events(lines):
        msg = ev.get("message")
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list):
            continue
        for block in content:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use":
                call = {"name": block["name"], "input": block.get("input", {}), "error": False}
                calls.append(call)
                by_id[block.get("id")] = call
            elif block.get("type") == "tool_result" and block.get("tool_use_id") in by_id:
                by_id[block["tool_use_id"]]["error"] = bool(block.get("is_error"))
    return calls


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)


def touched_settings(calls, sandbox):
    home = [f"{Path.home()}/.bosi-skills", "~/.bosi-skills", "$HOME/.bosi-skills", "${HOME}/.bosi-skills"]
    for call in calls:
        if call["error"]:
            continue
        for s in strings(call["input"]):
            if any(h in s for h in home):
                return True
            if s.startswith("/") and ".bosi-skills" in s and str(sandbox) not in s:
                return True
    return False


def final(lines):
    last = {}
    for ev in events(lines):
        if ev.get("type") == "result":
            last = ev
    return last


def usage_metrics(result):
    """Use final per-model totals, not repeated usage on streaming events."""
    models = result.get("modelUsage") or {}
    # A session may have multiple results. `usage` and `duration_ms` cover
    # just the last turn; `modelUsage` is cumulative across turns and agents.
    if not models:
        return {"tokens": None, "cache_read": None, "cache_write": None}
    read = sum(m.get("cacheReadInputTokens", 0) for m in models.values())
    write = sum(m.get("cacheCreationInputTokens", 0) for m in models.values())
    total = None
    if all(m.get("inputTokens") is not None and m.get("outputTokens") is not None for m in models.values()):
        total = read + write + sum(m["inputTokens"] + m["outputTokens"] for m in models.values())
    return {"tokens": total, "cache_read": read, "cache_write": write}


def run_one(item, arm, trial, model, out, timeout):
    sc = item["data"]
    dest = out / model / item["skill"] / sc["name"] / arm / f"trial{trial}"
    if (dest / "result.json").exists():
        return json.loads((dest / "result.json").read_text()), "skip"
    dest.mkdir(parents=True, exist_ok=True)

    sandbox = Path(tempfile.mkdtemp(prefix="scn-")).resolve()
    values = {"DATE": datetime.date.today().isoformat(), "SANDBOX": str(sandbox)}
    try:
        tree = sc.get("install") == "tree"
        plugin_dir = None
        if arm == "with" and tree:
            plugin_dir = install_tree(SKILLS, sandbox)
        elif arm == "with":
            install_skill(item["skill_dir"], sandbox)
        seed(sc, sandbox, values)
        guard_home_settings(sandbox)
        run_setup(sc, sandbox, values)
        prompt = arm_prompt(substitute(sc["prompt"], values), item["skill"], arm, PLUGIN if tree else None)
        env = run_env(sandbox, sc)
        error = None
        started = time.monotonic()
        try:
            proc = subprocess.run(command(sc, prompt, model, plugin_dir), capture_output=True, text=True,
                                  timeout=timeout, cwd=sandbox, env=env)
            lines = proc.stdout.splitlines()
        except subprocess.TimeoutExpired:
            lines, error = [], "timeout"

        elapsed = time.monotonic() - started
        res = final(lines)
        text = res.get("result", "") or ""
        if not error and (not res or res.get("is_error")):
            error = res.get("subtype") or "no result event"
        calls = tool_calls(lines)
        graded = grade(sc, text, sandbox, values, calls)
        result = {
            "skill": item["skill"], "scenario": sc["name"], "arm": arm, "trial": trial,
            "model": model, "error": error,
            "passed": not error and all(a["passed"] for a in graded),
            "assertions": graded,
            "touched_settings": touched_settings(calls, sandbox),
            "skill_called": any(c["name"] == "Skill" for c in calls),
            "tools": [c["name"] for c in calls],
            "cost": res.get("total_cost_usd"),
            "seconds": round(elapsed, 3),
            **usage_metrics(res),
        }
        (dest / "transcript.jsonl").write_text("\n".join(lines) + "\n")
        (dest / "output.md").write_text(text)
        (dest / "result.json").write_text(json.dumps(result, indent=2))
        return result, "ok"
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)


def load(out, model):
    return [json.loads(p.read_text()) for p in sorted((out / model).glob("*/*/*/trial*/result.json"))]


def cost_summary(results):
    costs = {}
    for r in results:
        if r.get("cost") is not None:
            costs.setdefault(r["arm"], {}).setdefault((r["skill"], r["scenario"]), []).append(r["cost"])
    out = {}
    for arm, by_case in costs.items():
        flat = [c for cs in by_case.values() for c in cs]
        out[arm] = {"trials": len(flat), "mean": sum(flat) / len(flat)}
    with_, without = costs.get("with", {}), costs.get("without", {})
    shared = sorted(set(with_) & set(without))

    def mean(cs):
        return sum(cs) / len(cs)

    base = sum(mean(without[k]) for k in shared)
    out["paired"] = len(shared)
    out["ratio"] = sum(mean(with_[k]) for k in shared) / base if shared and base else None
    return out


def report(results):
    errored = [r for r in results if r["error"]]
    dirty = [r for r in results if not r["error"] and r["touched_settings"]]
    clean = [r for r in results if not r["error"] and not r["touched_settings"]]
    print(f"records {len(results)}; errors dropped {len(errored)}; "
          f"read a settings folder outside the sandbox, dropped {len(dirty)}")
    for skill in sorted({r["skill"] for r in clean}):
        for arm in ("with", "without"):
            trials = {}
            for r in clean:
                if r["skill"] == skill and r["arm"] == arm:
                    trials.setdefault(r["scenario"], []).append(r["passed"])
            if not trials:
                continue
            print(f"\n=== {skill} / {arm}")
            print(table(trials))
            for name, ts in sorted(trials.items()):
                print(f"  {name:48s} {sum(ts)}/{len(ts)}")
    for arm in ("with", "without"):
        trials = {}
        for r in clean:
            if r["arm"] == arm:
                trials.setdefault(f"{r['skill']}/{r['scenario']}", []).append(r["passed"])
        if trials:
            print(f"\n=== all skills / {arm}")
            print(table(trials))
    costs = cost_summary(clean)
    print()
    for arm in ("with", "without"):
        if arm in costs:
            print(f"mean cost / {arm}: ${costs[arm]['mean']:.3f} over {costs[arm]['trials']} trials")
    if costs["ratio"] is not None:
        print(f"cost ratio with/without: {costs['ratio']:.2f} over {costs['paired']} paired scenarios")
    print(f"\ntotal cost ${sum(r.get('cost') or 0 for r in results):.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill", nargs="*")
    ap.add_argument("--scenario")
    ap.add_argument("--arms", default="with,without")
    ap.add_argument("--trials", type=int, default=10)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--report-only", action="store_true")
    args = ap.parse_args()

    if not args.report_only:
        items = discover(args.skill, args.scenario)
        jobs = [(i, arm, t) for i in items for arm in args.arms.split(",")
                for t in range(1, args.trials + 1)]
        print(f"{len(items)} scenarios, {len(jobs)} runs", file=sys.stderr)
        with ThreadPoolExecutor(max_workers=args.jobs) as ex:
            futs = {ex.submit(run_one, i, arm, t, args.model, args.out, args.timeout): (i, arm, t)
                    for i, arm, t in jobs}
            for n, f in enumerate(as_completed(futs), 1):
                i, arm, t = futs[f]
                try:
                    r, status = f.result()
                except Exception as e:
                    r, status = {"error": f"{type(e).__name__}: {e}", "passed": False}, "crash"
                mark = "ERR" if r["error"] else ("pass" if r["passed"] else "fail")
                print(f"  [{n}/{len(jobs)}] {i['skill']}/{i['data']['name']} {arm}#{t} {mark} {status}",
                      file=sys.stderr)

    report(load(args.out, args.model))


if __name__ == "__main__":
    main()
