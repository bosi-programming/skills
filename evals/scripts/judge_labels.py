#!/usr/bin/env python3

import argparse
import glob
import hashlib
import json
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import gen_cases

EVALS = pathlib.Path(__file__).resolve().parents[1]
OUT = EVALS / ".local" / "judge-labels"


def round_robin(items, k, rng):
    groups = {}
    for x in items:
        groups.setdefault(x["grader"], []).append(x)
    for g in groups.values():
        rng.shuffle(g)
    order = sorted(groups)
    picked = []
    while len(picked) < k and any(groups.values()):
        for name in order:
            if groups[name] and len(picked) < k:
                picked.append(groups[name].pop())
    return picked


def sample(pool, n, seed):
    rng = random.Random(seed)
    fails = [x for x in pool if not x["judge_passed"]]
    passes = [x for x in pool if x["judge_passed"]]
    n_fail = min(len(fails), n // 2)
    n_pass = min(len(passes), n - n_fail)
    picked = round_robin(fails, n_fail, rng) + round_robin(passes, n_pass, rng)
    return sorted(picked, key=lambda x: x["id"])


def split(labeled, seed):
    rng = random.Random(seed)
    out = {"train": [], "dev": [], "test": []}
    for label in (True, False):
        part = sorted((x for x in labeled if x["human"] == label), key=lambda x: x["id"])
        rng.shuffle(part)
        n_test = round(len(part) * 0.4)
        n_train = round(len(part) * 0.16)
        out["test"] += part[:n_test]
        out["train"] += part[n_test:n_test + n_train]
        out["dev"] += part[n_test + n_train:]
    return out


def rates(rows):
    tp = sum(1 for r in rows if r["human"] and r["judge_passed"])
    tn = sum(1 for r in rows if not r["human"] and not r["judge_passed"])
    n_pass = sum(1 for r in rows if r["human"])
    n_fail = len(rows) - n_pass
    return {
        "tpr": tp / n_pass if n_pass else None,
        "tnr": tn / n_fail if n_fail else None,
        "n_pass": n_pass, "n_fail": n_fail,
    }


def pool_from_runs(paths):
    criteria = {g["name"]: g["criteria"] for spec in gen_cases.CASES.values()
                for g in spec["graders"] if g["type"] == "llm"}
    pool, seen = [], set()
    for path in paths:
        data = json.loads(pathlib.Path(path).read_text())
        if not isinstance(data, list):
            continue
        for r in data:
            text = r.get("last_message") or ""
            for g in r.get("graders", []):
                if g["name"] not in criteria or "votes" not in g or not text:
                    continue
                key = hashlib.sha1(f"{g['name']}\n{text}".encode()).hexdigest()[:12]
                if key in seen:
                    continue
                seen.add(key)
                pool.append({
                    "id": key, "grader": g["name"], "case": r["case"].split("/")[-1],
                    "arm": r.get("arm"), "criteria": criteria[g["name"]], "response": text,
                    "judge_passed": bool(g["passed"]), "votes": g["votes"],
                    "source": pathlib.Path(path).name,
                })
    return pool


PAGE = """<!doctype html><meta charset="utf-8"><title>Judge labels</title>
<style>
body{font:15px/1.5 system-ui,sans-serif;max-width:860px;margin:2rem auto;padding:0 1rem;color:#222;background:#fafafa}
@media(prefers-color-scheme:dark){body{color:#ddd;background:#1b1b1b}pre,.crit{background:#262626!important}}
.crit{background:#eef;padding:.8rem;border-radius:6px}
pre{white-space:pre-wrap;background:#fff;padding:.8rem;border-radius:6px;border:1px solid #ccc4}
button{font-size:1rem;padding:.5rem 1.2rem;margin-right:.5rem;cursor:pointer}
.meta{color:#888;font-size:.85rem}
</style>
<p class="meta"><span id="pos"></span> · labelled <span id="done"></span> · keys: p = pass, f = fail, ← → move</p>
<h3>Criterion</h3><div class="crit" id="crit"></div>
<h3>Response</h3><pre id="resp"></pre>
<p><b>Your label:</b> <span id="label">none</span></p>
<button onclick="mark(true)">Pass (p)</button><button onclick="mark(false)">Fail (f)</button>
<button onclick="go(-1)">← Back</button><button onclick="go(1)">Next →</button>
<button onclick="save()">Download labels.json</button>
<script>
const ITEMS = __ITEMS__;
const KEY = "judge-labels";
let labels = JSON.parse(localStorage.getItem(KEY) || "{}"), i = 0;
const first = ITEMS.findIndex(x => !(x.id in labels)); if (first >= 0) i = first;
function show(){const x=ITEMS[i];
 document.getElementById("pos").textContent=`${i+1} / ${ITEMS.length} · ${x.case}`;
 document.getElementById("done").textContent=Object.keys(labels).length;
 document.getElementById("crit").textContent=x.criteria;
 document.getElementById("resp").textContent=x.response;
 document.getElementById("label").textContent= x.id in labels ? (labels[x.id]?"PASS":"FAIL") : "none";}
function mark(v){labels[ITEMS[i].id]=v;localStorage.setItem(KEY,JSON.stringify(labels));go(1);}
function go(d){i=Math.max(0,Math.min(ITEMS.length-1,i+d));show();}
function save(){const a=document.createElement("a");
 a.href=URL.createObjectURL(new Blob([JSON.stringify(Object.entries(labels).map(([id,human])=>({id,human})),null,1)],{type:"application/json"}));
 a.download="labels.json";a.click();}
document.addEventListener("keydown",e=>{if(e.key==="p")mark(true);if(e.key==="f")mark(false);
 if(e.key==="ArrowLeft")go(-1);if(e.key==="ArrowRight")go(1);});
show();
</script>
"""


def page(items):
    blind = [{k: x[k] for k in ("id", "case", "criteria", "response")} for x in items]
    data = json.dumps(blind).replace("</", "<\\/")
    return PAGE.replace("__ITEMS__", data)


def cmd_sample(args):
    paths = args.runs or sorted(glob.glob(str(EVALS / ".local" / "suite_a*.json")))
    pool = pool_from_runs(paths)
    items = sample(pool, args.n, args.seed)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "items.json").write_text(json.dumps(items, indent=1))
    (args.out / "label.html").write_text(page(items))
    fails = sum(1 for x in items if not x["judge_passed"])
    print(f"pool {len(pool)}; sampled {len(items)} ({fails} judge-fail, {len(items) - fails} judge-pass)")
    print(f"open {args.out / 'label.html'}")


def cmd_score(args):
    items = {x["id"]: x for x in json.loads((args.out / "items.json").read_text())}
    labels = json.loads(pathlib.Path(args.labels).read_text())
    labeled = [dict(items[lb["id"]], human=bool(lb["human"])) for lb in labels if lb["id"] in items]
    parts = split(labeled, args.seed)
    rows = parts[args.split]
    r = rates(rows)

    def fmt(v):
        return "n/a" if v is None else f"{v:.3f}"

    print(f"labelled {len(labeled)}; train {len(parts['train'])}, dev {len(parts['dev'])}, test {len(parts['test'])}")
    print(f"{args.split}: TPR {fmt(r['tpr'])} (n={r['n_pass']})  TNR {fmt(r['tnr'])} (n={r['n_fail']})")
    if args.split == "test":
        print("test set: measure once, do not tune the judge on what follows")
        return
    for x in rows:
        if x["human"] != x["judge_passed"]:
            kind = "false pass" if x["judge_passed"] else "false fail"
            print(f"\n[{kind}] {x['id']} {x['grader']} ({x['case']}, {x['arm']})")
            print("  " + x["response"][:300].replace("\n", " "))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=pathlib.Path, default=OUT)
    ap.add_argument("--seed", type=int, default=42)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample")
    s.add_argument("runs", nargs="*")
    s.add_argument("-n", type=int, default=100)
    s.set_defaults(func=cmd_sample)
    c = sub.add_parser("score")
    c.add_argument("labels")
    c.add_argument("--split", choices=("train", "dev", "test"), default="dev")
    c.set_defaults(func=cmd_score)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
