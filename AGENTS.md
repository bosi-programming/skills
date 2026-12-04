# AGENTS.md

Conventions for anything editing this repository.

## Coding

Always work on main. Never open a new branch. After finish a feature, bump the version, commit and push.

`.githooks/pre-commit` runs before each commit: `uvx ruff check .` (rules in
`ruff.toml`), every skill checker, every Python test and
`opencode/build-index.py`. Turn it on once per clone with
`git config core.hooksPath .githooks`. A commit goes in only when it passes.

The version is one number for the whole repository. A bump changes it in every
entry of `.claude-plugin/marketplace.json`, in `.codex-plugin/plugin.json` and in
`package.json`.

## Plugins

Each plugin is a folder under `skills/`, and a skill lives in the folder of its
plugin: `skills/<plugin>/<skill>/SKILL.md`. The plugins are `foundations`,
`quality`, `planning`, `journal`, `architecture` and `factory`.

To add a skill, put its folder in the plugin whose context it fits, add its path
to that plugin's `skills` list in `.claude-plugin/marketplace.json`, and run
`python3 opencode/build-index.py`. If it calls or reads a skill in another
plugin, that plugin must be in its plugin's `dependencies`, and the dependencies
must not form a cycle.

Every plugin entry's `source` is the repository root, so an installed plugin
carries the whole tree and a link into another plugin resolves.

## Referencing a skill's own bundled files

Never write `${CLAUDE_SKILL_DIR}`. It names one runtime, and these skills have to
read the same under any of them.

Point at a bundled file by a path relative to the `SKILL.md` that mentions it:

- `./references/patterns.md` — a file this skill owns.
- `../code/SKILL.md` — a sibling skill in the same plugin.
- `../../quality/code-standards/SKILL.md` — a skill in another plugin.

A shell command is the exception, because it runs from the repository under
work, not from the skill directory. There, use `$SKILL_DIR` and say in the prose
above the block what it is:

```bash
python3 "$SKILL_DIR/scripts/render_graph.py" model.json --check
```

Every path you write must resolve to a file that exists. A reference to a
missing file is worse than no reference: it sends the reader somewhere empty.

## Settings

A value that differs from person to person — a folder, a login, a default
mode, a list of values — never goes into a skill as a literal. It goes into the
settings folder, `.bosi-skills/`, one file per skill, which a skill reads from
the current folder, then `~/.bosi-skills/`, then its own default. The `setup`
skill writes it. This repository is public: a person's paths, employer, email
or values belong in their own settings folder, never here.

Every setting has a default, so a skill works for someone who never ran
`setup`. The default is what the skill did before the setting existed, unless
that was private to one person; then it is a neutral stand-in, and the old
value goes in that person's `~/.bosi-skills/`.

To add a setting:

1. Add the key to `KEYS` in `skills/foundations/setup/scripts/check-config.py`, with its
   default, or to `DERIVED` when the default is worked out at run time, and to
   the skill's entry in `CONSUMERS`. Run the check and watch it fail.
2. Add a row to the key table in `skills/foundations/setup/references/config.md`: key,
   default, what it does. Keys are `{skill}.{camelCaseName}`.
3. Add the key, without its group prefix, with its default to the frontmatter
   of `skills/foundations/setup/assets/bosi-skills/<group>.md`. A new group
   gets a new file there, ending in empty `## Guidance` and `## Learnings`.
4. Add a question for it to step 2 of `skills/foundations/setup/SKILL.md`.
5. In the skill that reads it, link `../setup/references/config.md` (or the
   right relative path) and name the key in backticks with its default.
6. Run `python3 skills/foundations/setup/scripts/check-config.py` until it passes.

Guidance too long for a key goes in `## Guidance` of the skill's own file, such
as `.bosi-skills/week-summary.md`. `## Learnings` in the same file is where the
factory skills write what a run taught them; `config.md` gives the rule.
