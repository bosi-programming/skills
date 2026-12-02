#!/usr/bin/env python3
"""Render the three-axis review page and its companion code page from a review JSON.

The model writes the findings; this script owns the layout, the ordering, the
counts, the escaping, the excerpts and the links. Offline, stdlib only.

Usage: render_page.py review.json --repo <checkout> --base <fixed point> [--out <dir>]
Prints the report path and the refs path. Exits 2 on a review JSON it refuses.
"""

import argparse
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
REPORT_TEMPLATE = ASSETS / "report-template.html"
REFS_TEMPLATE = ASSETS / "refs-template.html"
CONTEXT = 3
REF = re.compile(r"^([\w./@-]+\.[\w]+):(\d+)(?:-(\d+))?$")
CODE = re.compile(r"`([^`]+)`")

SPEC_GROUPS = [("defects", "Implementation defects", "hard"), ("partial", "Partial", "warn")]
STANDARDS_GROUPS = [("hard", "Hard violations", "hard"), ("flagged", "Flagged, not condemned", "warn"),
                    ("judgement", "Judgement calls · baselines", "soft")]
TESTS_GROUPS = [("hard", "Hard violations", "hard"), ("missing", "Missing tests", "warn"),
                ("judgement", "Judgement calls", "soft")]
MARK_COLOUR = {"met": "#5fb98a", "partial": "#e2b341", "unmet": "#f2777a"}


def slug_of(ref):
    return re.sub(r"[^A-Za-z0-9._-]", "-", str(ref))


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True).stdout


class Refs:
    def __init__(self, repo, base, refs_name):
        self.repo, self.base, self.refs_name = Path(repo), base, refs_name
        self.order, self.ids, self.missing = [], {}, []
        self.added = self._added_lines()

    def _added_lines(self):
        added, path, line = {}, None, 0
        for row in git(self.repo, "diff", f"{self.base}...HEAD", "--unified=0").splitlines():
            if row.startswith("+++ "):
                path = row[6:] if row.startswith("+++ b/") else None
            elif row.startswith("@@") and path:
                start = re.search(r"\+(\d+)", row)
                line = int(start.group(1)) if start else 0
            elif path and row.startswith("+"):
                added.setdefault(path, set()).add(line)
                line += 1
        return added

    def link(self, text):
        match = REF.match(text)
        if not match:
            return None
        path = match.group(1)
        if not (self.repo / path).is_file():
            if text not in self.missing:
                self.missing.append(text)
            return None
        if text not in self.ids:
            self.ids[text] = f"ref-{len(self.ids) + 1}"
            self.order.append((text, path, int(match.group(2)), int(match.group(3) or match.group(2))))
        return f"{self.refs_name}#{self.ids[text]}"


def inline(text, refs):
    out, last = [], 0
    for match in CODE.finditer(text or ""):
        out.append(html.escape(text[last:match.start()], quote=False))
        code = html.escape(match.group(1), quote=False)
        target = refs.link(match.group(1))
        out.append(f'<a href="{target}"><code>{code}</code></a>' if target else f"<code>{code}</code>")
        last = match.end()
    out.append(html.escape((text or "")[last:], quote=False))
    return "".join(out)


def require(value, what):
    if not value:
        raise ValueError(f"missing {what}")
    return value


def rule_line(rule, refs):
    if not rule:
        return ""
    if isinstance(rule, str):
        return f'<span class="rule">{inline(rule, refs)}</span>'
    line = f" (line {rule['line']})" if rule.get("line") else ""
    return f'<span class="rule"><b>{html.escape(rule["doc"])}</b>{line}: {inline(rule["text"], refs)}</span>'


def card(item, severity, refs, spec=False):
    parts = [f'<li class="f {severity}">', "<details>",
             f'<summary class="t">{inline(require(item.get("title"), "finding title"), refs)}</summary>']
    if spec:
        user = require(item.get("user"), f"user impact on spec finding {item.get('title')!r}")
        parts += ['<h4 class="user">How this affects the final user</h4>', f'<div class="d">{inline(user, refs)}</div>']
    for section in item.get("sections", []):
        if section.get("heading"):
            parts.append(f"<h4>{inline(section['heading'], refs)}</h4>")
        parts.append(f'<div class="d">{inline(section.get("body", ""), refs)}</div>')
    if item.get("rule"):
        parts.append(rule_line(item["rule"], refs))
    parts += ["</details>", "</li>"]
    return "\n".join(parts)


def group(title, items):
    return f'<div class="group">\n<h2>{title}</h2>\n<ul class="findings">\n' + "\n".join(items) + "\n</ul>\n</div>"


def marks():
    template = REPORT_TEMPLATE.read_text()
    found = {}
    for status, colour in MARK_COLOUR.items():
        match = re.search(rf'<svg class="mark"[^>]*?stroke="{colour}".*?</svg>', template, re.S)
        found[status] = " ".join(match.group(0).split()) if match else ""
    return found


def spec_panel(spec, refs):
    if spec.get("skipped"):
        return f'<div class="callout"><p>no spec available: {inline(spec["skipped"], refs)}</p></div>', None
    blocks = [group(title, [card(i, sev, refs, spec=True) for i in spec[key]])
              for key, title, sev in SPEC_GROUPS if spec.get(key)]
    criteria = spec.get("criteria", [])
    met = sum(1 for c in criteria if c.get("status") == "met")
    if criteria:
        svg = marks()
        rows = []
        for c in criteria:
            status = c.get("status", "unmet")
            rows.append(f'<div class="ac"><details><summary>{svg.get(status, "")}<b>{html.escape(c["id"])} · '
                        f'{inline(c.get("name", ""), refs)}</b></summary><div class="body">{inline(c.get("body", ""), refs)}'
                        "</div></details></div>")
        blocks.append(f'<div class="group">\n<h2>Acceptance criteria · {met} of {len(criteria)} met</h2>\n'
                      '<div class="acs">\n' + "\n".join(rows) + "\n</div>\n</div>")
    scope = spec.get("scope")
    if scope and scope.get("commits"):
        rows = [f'<div class="commit"><span class="sha">{html.escape(c["sha"][:7])}</span><span class="msg"><b>'
                f'{html.escape(c["subject"])}</b> {inline(c.get("why", ""), refs)}</span>'
                + ('<span class="tag creep">creep</span>' if c.get("creep") else "") + "</div>"
                for c in scope["commits"]]
        blocks.append(f'<div class="group">\n<h2>Scope · {inline(scope.get("verdict", ""), refs)}</h2>\n'
                      '<div class="commits">\n' + "\n".join(rows) + "\n</div>\n</div>")
    if spec.get("notes"):
        blocks.append(group("Notes", [card(i, "soft", refs, spec=True) for i in spec["notes"]]))
    counts = {"met": met, "criteria": len(criteria), "partial": len(spec.get("partial", [])),
              "creep": sum(1 for c in (scope or {}).get("commits", []) if c.get("creep")),
              "defects": len(spec.get("defects", []))}
    return "\n".join(blocks) or '<div class="callout"><p>No spec findings.</p></div>', counts


def axis_panel(axis, groups, refs, skipped_label):
    if axis.get("skipped"):
        return f'<div class="callout"><p>{skipped_label}: {inline(axis["skipped"], refs)}</p></div>', None
    blocks = [group(title, [card(i, sev, refs) for i in axis[key]]) for key, title, sev in groups if axis.get(key)]
    counts = [len(axis.get(key, [])) for key, _, _ in groups]
    return "\n".join(blocks) or '<div class="callout"><p>No findings on this axis.</p></div>', counts


def pills(entries):
    return "".join(f'<span class="pill {cls}">{text}</span>' for cls, text in entries)


def board(spec_counts, std_counts, test_counts):
    spec = pills([("ok", "no spec available")]) if spec_counts is None else pills([
        ("ok", f"{spec_counts['met']} / {spec_counts['criteria']} criteria met"),
        ("warn", f"{spec_counts['partial']} partial"), ("hard", f"{spec_counts['creep']} scope creep"),
        ("hard", f"{spec_counts['defects']} defects")])
    std = pills([("hard", f"{std_counts[0]} hard violations"), ("warn", f"{std_counts[1]} flagged tensions"),
                 ("soft", f"{std_counts[2]} judgement calls")])
    tests = pills([("ok", "no tests to review")]) if test_counts is None else pills([
        ("hard", f"{test_counts[0]} hard violations"), ("warn", f"{test_counts[1]} missing tests"),
        ("soft", f"{test_counts[2]} judgement calls")])
    return ('<div class="board">\n'
            f'<div class="card spec" data-goto="spec"><h2>Spec</h2><div class="tally">{spec}</div></div>\n'
            f'<div class="card standards" data-goto="standards"><h2>Standards</h2><div class="tally">{std}</div></div>\n'
            f'<div class="card tests" data-goto="tests"><h2>Tests</h2><div class="tally">{tests}</div></div>\n'
            "</div>")


def tabs(spec_counts, std_counts, test_counts):
    nav = re.search(r'<nav class="tabs".*?</nav>', REPORT_TEMPLATE.read_text(), re.S).group(0)
    labels = [
        "no spec" if spec_counts is None else f"{spec_counts['met']}/{spec_counts['criteria']} met · {spec_counts['defects']} defects",
        f"{std_counts[0]} hard · {std_counts[1]} warn · {std_counts[2]} soft",
        "skipped" if test_counts is None else f"{test_counts[0]} hard · {test_counts[1]} missing · {test_counts[2]} soft",
    ]
    for label in labels:
        nav = re.sub(r'<span class="tab-count">[^<]*\{\{[^<]*</span>', f'<span class="tab-count">{label}</span>', nav, count=1)
    return nav


def residual(items, refs):
    cards = []
    for item in items:
        require(item.get("title"), "not-verified title")
        require(item.get("settle"), f"'settle' on not-verified {item.get('title')!r}")
        parts = ['<li class="f warn">', "<details>", f'<summary class="t">{inline(item["title"], refs)}</summary>']
        if item.get("missing"):
            parts += ["<h4>What is missing</h4>", f'<div class="d">{inline(item["missing"], refs)}</div>']
        if item.get("notRun"):
            parts += ["<h4>What was not run</h4>", f'<div class="d">{inline(item["notRun"], refs)}</div>']
        if item.get("claimed"):
            parts += ["<h4>What is claimed instead</h4>", f'<div class="d">{inline(item["claimed"], refs)}</div>']
        parts += ["<h4>What would settle it</h4>", f'<div class="d">{inline(item["settle"], refs)}</div>', "</details>", "</li>"]
        cards.append("\n".join(parts))
    if not cards:
        return ""
    return '<section id="residual">\n' + group("Not verified", cards) + "\n</section>"


def cross(text, refs):
    if not text:
        return ""
    svg = re.search(r'<section id="cross">.*?(<svg.*?</svg>)', REPORT_TEMPLATE.read_text(), re.S).group(1)
    return ('<section id="cross"><div class="callout"><h3>' + svg + " Two axes disagree with each other</h3>"
            f"<p>{inline(text, refs)}</p><p>This is a note, not a rerank. Neither axis outranks the other here.</p>"
            "</div></section>")


def header(data):
    links = [f'<a href="{html.escape(data["prUrl"])}">{html.escape(data["repo"])}#{html.escape(str(data["pr"]))}</a>'] \
        if data.get("prUrl") else []
    if data.get("issueUrl"):
        links.append(f'<a href="{html.escape(data["issueUrl"])}">{html.escape(data.get("issueKey", "issue"))}</a>')
    if data.get("state"):
        links.append(f"<span>{html.escape(data['state'])}</span>")
    sep = '<span style="color:var(--border)">/</span>'
    eyebrow = sep.join(["<span>Three-axis review</span>"] + links)
    prefix = f'<span class="mono">{html.escape(data["prefix"])}</span> ' if data.get("prefix") else ""
    return f'<header>\n<div class="eyebrow">{eyebrow}</div>\n<h1>{prefix}{html.escape(data.get("title", ""))}</h1>\n</header>'


def excerpts(refs, data):
    head_sha = git(refs.repo, "rev-parse", "HEAD").strip()
    snips = []
    for text, path, start, end in refs.order:
        lines = (refs.repo / path).read_text(errors="replace").splitlines()
        lo, hi = max(1, start - CONTEXT), min(len(lines), end + CONTEXT)
        short = []
        if start - CONTEXT < 1:
            short.append("start of file")
        if end + CONTEXT > len(lines):
            short.append("end of file")
        added = refs.added.get(path, set())
        touched = " · touched by this PR" if any(n in added for n in range(start, end + 1)) else ""
        note = f" · short of three lines, {' and '.join(short)}" if short else ""
        rows = []
        for n in range(lo, hi + 1):
            classes = " ".join(c for c, on in (("add", n in added), ("hit", start <= n <= end)) if on)
            attr = f' class="{classes}"' if classes else ""
            mark = "+" if n in added else " "
            code = html.escape(lines[n - 1] if n <= len(lines) else "", quote=False)
            rows.append(f'<tr{attr}><td class="ln">{n}</td><td class="mk">{mark}</td><td class="cd">{code}</td></tr>')
        gh = f'https://github.com/{data["repo"]}/blob/{head_sha}/{path}#L{start}-L{end}' if data.get("repo") else ""
        link = f'<a class="gh" href="{html.escape(gh)}">open on GitHub &rarr;</a>' if gh else ""
        snips.append(f'<div class="snip" id="{refs.ids[text]}">\n<div class="hd"><span class="fp">{html.escape(path)}</span>'
                     f'<span class="rg">lines {lo}&ndash;{hi}, highlighting {start}&ndash;{end}{touched}{note}</span>{link}</div>\n'
                     "<table>\n" + "\n".join(rows) + "\n</table>\n</div>")
    return head_sha, snips


def refs_page(refs, data, report_name):
    template = REFS_TEMPLATE.read_text()
    report_style = re.search(r"<style>.*?</style>", REPORT_TEMPLATE.read_text(), re.S).group(0)
    head = template[:template.index("<body>")]
    head = head.replace("{{REPO}}", html.escape(data.get("repo", ""))).replace("{{PR}}", html.escape(str(data.get("pr", ""))))
    head = head.replace("<style>", report_style + "\n<style>", 1)
    head_sha, snips = excerpts(refs, data)
    footer = ""
    if refs.missing:
        items = "".join(f"<li><code>{html.escape(m)}</code> is not in this checkout, so it has no excerpt.</li>" for m in refs.missing)
        footer = f"<footer><b>{len(refs.missing)} references are missing.</b><ul>{items}</ul></footer>"
    body = ("<body>\n<div class=\"wrap\">\n<header><div class=\"eyebrow\"><span>Referenced code</span></div>"
            "<h1>Every line the review points at</h1></header>\n"
            f'<a class="backlink" href="{report_name}">&larr; back to the review</a>\n'
            f'<p class="ctxnote">Read at <code>{head_sha}</code>, the commit the review was written against. '
            "Each excerpt carries three lines above and below the range the finding names. Lines this PR added are "
            "marked <code>+</code>.</p>\n" + "\n".join(snips) + f"\n{footer}\n</div>\n</body>\n</html>\n")
    return head + body


def render(data, repo, base, out):
    slug = slug_of(data.get("pr") or data.get("ref") or "review")
    report_name, refs_name = f"review-{slug}.html", f"review-{slug}-refs.html"
    refs = Refs(repo, base, refs_name)
    spec_html, spec_counts = spec_panel(data.get("spec", {}), refs)
    std_html, std_counts = axis_panel(data.get("standards", {}), STANDARDS_GROUPS, refs, "no standards to review")
    std_counts = std_counts or [0, 0, 0]
    test_html, test_counts = axis_panel(data.get("tests", {}), TESTS_GROUPS, refs, "no tests to review")
    tail = cross(data.get("cross"), refs) + "\n" + residual(data.get("notVerified", []), refs)
    template = REPORT_TEMPLATE.read_text()
    head = template[:template.index("<body>")]
    head = re.sub(r"\{\{[A-Z_]+\}\}", lambda m: html.escape(str(data.get("pr", ""))) if m.group(0) == "{{PR}}"
                  else html.escape(data.get("repo", "")), head)
    script = template[template.index("<noscript>"):]
    body = ("<body>\n<div class=\"wrap\">\n" + header(data) + "\n" + board(spec_counts, std_counts, test_counts) + "\n"
            + tabs(spec_counts, std_counts, test_counts) + '\n<div class="panels">\n'
            f'<section id="spec" role="tabpanel" aria-labelledby="tab-spec">\n{spec_html}\n</section>\n'
            f'<section id="standards" role="tabpanel" aria-labelledby="tab-standards" hidden>\n{std_html}\n</section>\n'
            f'<section id="tests" role="tabpanel" aria-labelledby="tab-tests" hidden>\n{test_html}\n</section>\n'
            "</div>\n" + tail + "\n</div>\n")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    report, refs_path = out / report_name, out / refs_name
    report.write_text(head + body + script)
    refs_path.write_text(refs_page(refs, data, report_name))
    return report, refs_path


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("review")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--base", required=True)
    parser.add_argument("--out", default=".scratch")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.review).read_text())
        report, refs = render(data, args.repo, args.base, args.out)
    except (ValueError, KeyError) as error:
        print(f"render_page: {error}", file=sys.stderr)
        return 2
    print(report.resolve())
    print(refs.resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main())
