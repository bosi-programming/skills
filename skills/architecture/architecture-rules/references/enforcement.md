# Enforcement

Tools that can check a structure rule, by ecosystem. Use the one the project
already has before adding another. Read the docs for the installed version
before writing config: option names change between versions.

## JavaScript and TypeScript

| Tool | Checks | Where the config goes |
|---|---|---|
| dependency-cruiser | Forbidden imports between paths, cycles, orphans, deep imports | `.dependency-cruiser.js`, `forbidden` rules with `from` and `to` paths |
| eslint-plugin-boundaries | Which element types may import which | ESLint config, `boundaries/elements` settings plus its dependency rule |
| ESLint `no-restricted-imports` | Banned packages or paths, per folder through `overrides` | ESLint config |
| Nx `@nx/enforce-module-boundaries` | Allowed imports between projects by tag, deep imports into a lib | ESLint config `depConstraints`, tags in each `project.json` |
| madge | Cycles | `madge --circular <entry>` in CI |
| `exports` in `package.json` | A package's public entry points | the package's `package.json` |

## Python

| Tool | Checks | Where the config goes |
|---|---|---|
| import-linter | `layers`, `forbidden` and `independence` contracts between modules | `.importlinter` or `[tool.importlinter]` in `pyproject.toml` |
| Ruff `TID251` (banned-api) | Banned modules or names | `[tool.ruff.lint.flake8-tidy-imports.banned-api]` |

## JVM

| Tool | Checks | Where the config goes |
|---|---|---|
| ArchUnit | Layers, package dependencies, naming, annotations | Test classes run with the build |
| Konsist (Kotlin) | Layers, naming, placement | Test classes |

## Go

| Tool | Checks | Where the config goes |
|---|---|---|
| `internal/` folders | Packages outside a tree cannot import it | Folder layout; the compiler enforces it |
| depguard (golangci-lint) | Banned or allowed imports per file glob | `.golangci.yml` |

## .NET

| Tool | Checks | Where the config goes |
|---|---|---|
| NetArchTest or ArchUnitNET | Layers, dependencies, naming | Test projects |
| Project references | Which project may reference which | `.csproj` files |

## Rust

| Tool | Checks | Where the config goes |
|---|---|---|
| Crate boundaries and `pub(crate)` | Public surface between crates and modules | `Cargo.toml` and visibility |
| cargo-deny | Banned third-party crates | `deny.toml` |

## Any repository

| Tool | Checks | Where the config goes |
|---|---|---|
| CODEOWNERS | A named owner reviews changes under a path | `.github/CODEOWNERS` |
| `review` | Anything no tool can check | The rules file; `better-code-review` reads it as the repository's own standard |

## Picking

- A rule about which path may import which: an import checker from the table.
- A rule about the public surface: `exports`, `internal/`, visibility, or a
  deep-import rule in the import checker.
- A rule about naming or placement: ArchUnit or Konsist on the JVM; elsewhere
  a short script in CI, or `review`.
- A rule about how code behaves (where it logs, which pattern it uses):
  usually `review`.
