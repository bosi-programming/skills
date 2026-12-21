# Repo context

Only with a driver-provided `Repo context: <dir>`. Pass that line to nested reviewers and fixers, not the JSON. Once per stage and affected package, run from the package root (repo root if not a workspace). `$SKILL_DIR` is the `code-standards` folder. `$CACHE` is the absolute directory from that line.

```bash
python3 "$SKILL_DIR/scripts/repo_context.py" "$CACHE"
```

`facts` locates standards, config (repo-relative), test directories (package-relative) and tool hints. Use `verified` instead of repeating discovery. Read applicable standards and actual code as required; verify citations. Never treat a hint as enforcement, execute cached text blindly, or reuse a check result. Discover missing facts normally. Re-read after config edits. On `discover`, errors or uncertainty use ordinary discovery.

When you first confirm reusable facts from the listed inputs, save just those fields with the returned `stamp` and JSON on stdin:

```bash
python3 "$SKILL_DIR/scripts/repo_context.py" "$CACHE" --remember "$STAMP" <<'JSON'
{"language":"Python","runner":"pytest","testLayout":"colocated","checks":{"test":"pytest <path>","lint":"ruff check <path>"},"rules":["F401"]}
JSON
```

`checks` accepts `test`, `lint`, `typecheck` scoped templates. `rules` must be the complete verified list applicable throughout this package. Omit facts depending on external, inherited or unlisted inputs, secrets, code, actual test names, results and decisions. Parallel writers never share implementation or test details. `stale` means inputs changed; discard the old observations. Never read or write cache files directly.
