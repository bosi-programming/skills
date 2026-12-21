#!/usr/bin/env python3
"""Collect a week of the user's GitHub work as JSON, with every date read from the PR itself.

`gh search --merged-at` misses merges and `--updated` over-counts reviews, so
the search results are only candidates: each merge is checked against the PR's
`merged_at`, and each review against its `submitted_at`. Read-only.

Usage: github_week.py --start YYYY-MM-DD --end YYYY-MM-DD [--login LOGIN]
"""

import argparse
import json
import subprocess
import sys
from collections import Counter

PR_FIELDS = "title,url,repository,number"


def gh(*args):
    proc = subprocess.run(["gh", *args], capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)}: {proc.stderr.strip()}")
    return parse_pages(proc.stdout)


def parse_pages(text):
    decoder, values, at = json.JSONDecoder(), [], 0
    text = text.strip()
    while at < len(text):
        value, at = decoder.raw_decode(text, at)
        values.append(value)
        while at < len(text) and text[at].isspace():
            at += 1
    if len(values) == 1:
        return values[0]
    return [item for page in values for item in (page if isinstance(page, list) else [page])]


def search(*flags, fields=PR_FIELDS):
    return gh("search", "prs", *flags, "--limit", "200", "--json", fields)


def key(pr):
    return pr["repository"]["nameWithOwner"], pr["number"]


def brief(pr, **extra):
    repo, number = key(pr)
    return {"repo": repo, "number": number, "title": pr.get("title"), "url": pr.get("url"), **extra}


def in_range(stamp, start, end):
    return bool(stamp) and start <= stamp[:10] <= end


def authored(start, end, errors):
    window = f"{start}..{end}"
    candidates = {}
    for flags in (("--merged-at", window), ("--created", window), ("--updated", window)):
        try:
            for pr in search("--author=@me", *flags, fields=PR_FIELDS + ",state"):
                candidates.setdefault(key(pr), {**pr, "created": False})
                if flags[0] == "--created":
                    candidates[key(pr)]["created"] = True
        except RuntimeError as error:
            errors.append(str(error))
    merged, later, unmerged = [], [], []
    for (repo, number), pr in sorted(candidates.items()):
        try:
            merged_at = gh("api", f"repos/{repo}/pulls/{number}").get("merged_at")
        except RuntimeError as error:
            errors.append(str(error))
            continue
        if in_range(merged_at, start, end):
            merged.append(brief(pr, mergedAt=merged_at))
        elif merged_at and pr["created"]:
            later.append(brief(pr, mergedAt=merged_at))
        elif not merged_at and str(pr.get("state", "")).lower() == "closed":
            unmerged.append(brief(pr))
    return merged, later, unmerged


def reviews(start, end, login, errors):
    try:
        found = search("--reviewed-by=@me", f"--updated={start}..{end}", fields=PR_FIELDS + ",author")
    except RuntimeError as error:
        errors.append(str(error))
        found = []
    candidates = [pr for pr in found if (pr.get("author") or {}).get("login") != login]
    kept = []
    for pr in candidates:
        repo, number = key(pr)
        try:
            mine = [r for r in gh("api", f"repos/{repo}/pulls/{number}/reviews", "--paginate")
                    if (r.get("user") or {}).get("login") == login and in_range(r.get("submitted_at"), start, end)]
            if not mine:
                continue
            comments = [c for c in gh("api", f"repos/{repo}/pulls/{number}/comments", "--paginate")
                        if (c.get("user") or {}).get("login") == login and in_range(c.get("created_at"), start, end)]
        except RuntimeError as error:
            errors.append(str(error))
            continue
        kept.append(brief(pr, author=pr["author"]["login"], inline=len(comments),
                          bodies=sum(1 for r in mine if (r.get("body") or "").strip())))
    return {
        "candidates": len(candidates),
        "prs": kept,
        "byRepo": dict(Counter(p["repo"] for p in kept)),
        "byAuthor": dict(Counter(p["author"] for p in kept)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)
    parser.add_argument("--compact", action="store_true", help="print JSON on one line")
    parser.add_argument("--login")
    args = parser.parse_args()
    errors = []
    login = args.login or gh("api", "user").get("login")
    merged, later, unmerged = authored(args.start, args.end, errors)
    result = {
        "range": [args.start, args.end],
        "login": login,
        "merged": merged,
        "createdMergedLater": later,
        "closedUnmerged": unmerged,
        "reviews": reviews(args.start, args.end, login, errors),
        "errors": errors,
    }
    options = {"separators": (",", ":"), "ensure_ascii": False} if args.compact else {"indent": 1}
    print(json.dumps(result, **options))
    return 0


if __name__ == "__main__":
    sys.exit(main())
