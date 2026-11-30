import csv
import io
import json
import os
import sys
import urllib.request
from pathlib import Path

FIELDS = ["date", "clones", "unique_cloners", "views", "unique_visitors"]
HISTORY = Path(__file__).resolve().parents[2] / "metrics" / "traffic.csv"


def merge(history, clones, views):
    rows = {row["date"]: row for row in csv.DictReader(io.StringIO(history))}
    today = {}
    for entry in clones.get("clones", []):
        date = entry["timestamp"][:10]
        today.setdefault(date, {"date": date, "clones": 0, "unique_cloners": 0, "views": 0, "unique_visitors": 0})
        today[date].update(clones=entry["count"], unique_cloners=entry["uniques"])
    for entry in views.get("views", []):
        date = entry["timestamp"][:10]
        today.setdefault(date, {"date": date, "clones": 0, "unique_cloners": 0, "views": 0, "unique_visitors": 0})
        today[date].update(views=entry["count"], unique_visitors=entry["uniques"])
    rows.update(today)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    for date in sorted(rows):
        writer.writerow(rows[date])
    return out.getvalue()


def fetch(repo, kind, token):
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/traffic/{kind}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28"},
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    token = os.environ["TRAFFIC_TOKEN"]
    history = HISTORY.read_text() if HISTORY.exists() else ""
    HISTORY.parent.mkdir(exist_ok=True)
    HISTORY.write_text(merge(history, fetch(repo, "clones", token), fetch(repo, "views", token)))
    print(f"wrote {HISTORY.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
