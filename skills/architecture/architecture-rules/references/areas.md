# Areas

Each area has a code, used in rule IDs as `AR-<CODE>-<NN>`. For each one: what
to look at in the code, what to ask, and a sample rule. The samples show the
shape a rule takes; they are not defaults to copy.

## BND — Boundaries and layers

**Look at:** the units from `import-graph.py`, the folder names, and what kind
of code each folder holds (screens, handlers, domain logic, data access,
clients for other services).

**Ask:**

- What does each unit own? Is there code in a unit that belongs in another?
- Are there layers, and in what order? Does every unit sit in one layer?
- Where does a new kind of code go when no unit fits?

**Sample:** `AR-BND-01` — Code under `src/domain/` must not import from
`src/infra/` or `src/ui/`.

## DEP — Dependency direction

**Look at:** the edges and cycles from `import-graph.py`; which units import
the framework, the ORM or the HTTP client; the third-party packages each unit
uses.

**Ask:**

- For each edge that points the "wrong" way, is it allowed or is it debt?
- Must the graph have no cycles?
- Which units may use the framework, the database driver, or a given
  third-party package, and which must stay free of them?

**Sample:** `AR-DEP-02` — Only `src/infra/` may import `pg` or `@prisma/client`.

## API — Public surface of a module

**Look at:** `index` or barrel files, `exports` in `package.json`, `__init__.py`
re-exports, Go `internal/` folders; imports that reach past a module's front
door into its files (`@acme/core/src/utils/x`).

**Ask:**

- Does each module have one entry point other modules must import through?
- May another module import a file deep inside it?
- What makes a symbol public, and who may change it?

**Sample:** `AR-API-01` — Code outside `libs/core/` must import it only through
`@acme/core`, never through a path inside it.

## DAT — Data and state

**Look at:** where reads and writes to the database, the cache and remote APIs
happen; who defines the schema and the types for it; how the UI holds state
(local state, a store, a server cache); where data gets copied and mutated.

**Ask:**

- Which layer may talk to the database or a remote API?
- Which module owns each table or entity, and may another write to it?
- Where does shared UI state live, and what stays local to a component?

**Sample:** `AR-DAT-03` — Only the module that owns a table may write to it;
other modules call that module.

## ERR — Errors and side effects

**Look at:** how errors are thrown, wrapped and returned across units; where
logging happens; where side effects (network, disk, time, randomness) sit
relative to pure logic.

**Ask:**

- How does an error cross a unit's edge: thrown, returned as a value, mapped to
  a domain error?
- Which layer logs, and which only throws?
- Must side effects stay at the edges, with the core pure?

**Sample:** `AR-ERR-01` — `src/domain/` must not log; it returns or throws a
domain error, and the handler that called it logs.

## PAT — Design patterns

**Look at:** the patterns the code repeats: dependency injection, repository,
service objects, hooks, higher-order components, event emitters, the way new
features are wired in. Count how many places use each and where the code mixes
two ways of doing the same thing.

**Ask:**

- Which pattern is the way to do this here, and which old one should new code
  stop using?
- Where two patterns do the same job, which one stays?

**Sample:** `AR-PAT-02` — New data access must go through a repository in
`src/infra/repositories/`; no new raw query in a service.

## NAM — Naming and placement

**Look at:** file and folder names, suffixes (`.service.ts`, `_handler.go`),
how a feature's files are grouped (by kind or by feature), where tests sit.

**Ask:**

- Is the code grouped by feature or by kind, and which should new code follow?
- What name and folder does each kind of file get?

**Sample:** `AR-NAM-01` — Each feature lives in `src/features/<feature>/`, with
its components, hooks and tests inside that folder.

## TST — Tests and boundaries

**Look at:** which layers have tests, what each test mocks, and whether tests
cross unit boundaries.

**Ask:**

- At which boundary do tests replace the real thing with a fake?
- Which layers must have tests of their own?

**Sample:** `AR-TST-01` — Tests of `src/domain/` must use no mocks of
`src/infra/`; they pass in fakes through the domain's own interfaces.

Leave how a test is written to `code-standards`; this area covers only where
tests sit and which boundaries they cross.

## UI — Design system

Only when the target renders a user interface.

**Look at:** design tokens (colours, spacing, type) and where they are
defined; hard-coded values in styles; the shared component library and how
often screens build their own button or input instead; the styling approach
(CSS modules, utility classes, CSS-in-JS).

**Ask:**

- Must screens use the shared components when one exists?
- May a style use a raw colour or size, or only a token?
- Which styling approach is the one new code uses?

**Sample:** `AR-UI-01` — Code under `src/features/` must take colours and
spacing from the tokens in `src/theme/`, never as literal values.
