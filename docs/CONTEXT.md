# Isthmos — Working Context

Copy of the working context kept in isthmos/.github/docs. It is non-authoritative (AGENTS.md §1):
issues, their epics and accepted RFCs win on any difference.

This file hands off the context of the design conversation held in Claude (December 2026) so that
any session (Claude Code, other agents, humans) can continue from the same point.
It is temporary: its content must end up in GitHub issues, RFCs and the `spec` repository.
Once that happens, delete this file.


---

## 1. What Isthmos is

A strongly typed programming language for health software. Its purpose is to solve technical,
syntactic and semantic interoperability inside the language itself, so developers can build
health applications without being experts in HL7 FHIR, openEHR, IHE or clinical terminologies.

- Name: **Isthmos** (previously "Istmo"; renamed because of an existing Rust crate `istmo`).
- Domain: isthmos.org. GitHub organization: `isthmos`, display name "Isthmos Health".
- Everything public is in **English**. All repositories are **private until the first beta**,
  except `.github`, made public on 2026-12-06 (organization profile and default community files).
- Legal home (Meddyg, personal, or a dedicated "Isthmos" legal entity) is **not decided yet**.
- File extension `.isthmos`, MIME type `text/x-isthmos`.
- License chosen: **Apache-2.0**.

## 2. Language design decisions

### Syntax
- Python-like indentation, English keywords.
- **Explicit types everywhere**: `let name: Type = value`, `const`, parameters, return types,
  `-> none`, typed anonymous functions `function(item: T) -> bool: ...`, typed `match` bindings.
- **No single-letter identifiers**; names must be descriptive.
- `function` for free functions, `method` inside classes. **No dunder methods** (`__init__` etc.).
- Compact type notation (decided explicitly; a fully "declarative" notation like
  `list of Patient` was evaluated and **rejected** as less clear and pragmatic):
  `T?`, `list[T]`, `nonempty[T]`, `map[K, V]`, `set[T]`, `Code[ValueSet]`, `Task[T]`,
  `Quantity[dimension]` (UCUM), `Id[T]`, `Ref[T]`, `PHI[T]`.

### Classes
- `constructor(private readonly name: T)` parameter properties, `this`, `extends`, `implements`.
- Modifiers: `public` (default), `private`, `protected`, `abstract`, `override` (mandatory),
  `static`, `readonly`. Single inheritance.

### Errors and contracts
- `error Name(field: T)` declarations, `raise`, `raises` in signatures (compiler-enforced).
- `try` / `except` / `finally` (chosen over try/catch).
- `require` / `ensure` contracts; `expect` in tests.

### Concurrency (v0.2)
- `async function` returns `Task[T]`, consumed with `await`. **No user-facing promises.**
- Structured parallelism block (keyword to be decided by RFC) with cancellation and error propagation.

### Health-specific features
- Built-in namespaces that connect to preconfigured implementations:
  `fhir`, `snomed`, `loinc`, `icd`, `ucum`, `atc`, `whodrug`, `meddra`, `openehr`, `openhie`,
  `ihe`, `smart`, `db` (also `dicom`, `hl7v2`, `gs1`). They are predeclared names that cannot be
  redefined, not keywords (2026-12-11). Example intent: `meddra.smq.find(...)`.
- Reserved words: full list in chapter 01 (spec#19), all reserved from v0.1; allowed as member names
  after `.`, field names and named-argument names. `map[K, V]` is the map type; the mapping
  declaration is `mapping`.
- Profiles (chapter 17, spec#38): imported from installed IGs in v0.3 (isthmos/isthmos#87),
  declared with `profile` and exported to FSH in v0.4 (isthmos/isthmos#89). Nominal, narrowed with
  `conforms`; `Code[ValueSet]` with exhaustive `match`.
- Canonical `model` with `maps to fhir` / `maps to openehr` (maps without depending on either);
  compiled to FHIRconnect and run on openFHIR.
- Multi-storage: primary plus replicas through an outbox.
- **Audit and Provenance** (AuditEvent per IHE BALP) on by default in development and production;
  adjusted by installed IG profiles.
- **Consent** only in production, only for patient data, requires a Consent profile
  (even a local one); error `ConsentDenied`.
- IHE transactions with typed actors (PDQm ITI-78, PIXm ITI-83, MHD ITI-65/67/68).
- Declarative `authorization` block applied to Keycloak through its admin API:
  `isthmos auth plan / apply / check`.
- Scopes: SMART v2 plus IHE transaction scopes, typed: `smart.patient(...)`, `ihe.scope(ITI_78)`;
  `requires`, `token.permits`.
- Data access: `db` for legacy databases (read-only by default); `dataset` compiled to
  SQL on FHIR ViewDefinition; typed AQL with `query` / `aql"""..."""`.
- MCP: `isthmos mcp` dev server; apps can expose `mcp` blocks with PHI denied by default.

### Packages and tooling
- `isthmos install` / `uninstall`; `isthmos-packages.json` + lock file; `isthmos.toml` only for runtime config.
- IG precedence: institutional > national > international > base. FHIR version inferred from IGs; R6 as ballot.
- `isthmos services` starts local servers (HAPI FHIR, Firely Server, Microsoft FHIR Server,
  Snowstorm, WHO ICD-API container, EHRbase, Keycloak, Orthanc).
- Supply-chain security: no install scripts, content-addressed store (no node_modules black hole),
  minimum version selection, 7-day quarantine, Sigstore-style provenance, SBOM, capability declarations.
- Third-party packages allowed; `extern` means Rust crates in the backend and `extern component` (React) in a view.

### Implementation
- Parser and language server: decided by RFC 0009 (isthmos/rfcs#7; RFC 0006 Langium withdrawn 2026-12-11); Tree-sitter grammar in parallel for editors and GitHub.
- Execution: **Isthmos transpiles to Rust from the alpha onwards** (decision of 2026-12-09; replaces
  "TypeScript on Node.js for alpha"). Three RFCs: RFC 0009 compiler and LSP implementation language
  (isthmos/rfcs#7; the human leans toward TypeScript/Langium emitting Rust); Rust target for v0.1
  (mapping, `isthmos-runtime` crate, cargo pipeline, diagnostics); Rust target for v0.2 (inheritance,
  async). rust-anything (incremental migration tool) was evaluated and **rejected** (2026-12-10);
  principle kept: any future migration uses the golden and conformance suites as equivalence oracle.
- Compiler passes are pure functions over a simple data representation, separate from the Langium
  AST (principle for the "Compiler stage contracts" RFC).
- **view and api** (decision of 2026-12-11): class, interface, concurrency, api and view are kept.
  The language core and the backend are generated in Rust; `view` is a higher-level layer that
  compiles to React. `isthmos build` writes `dist/backend` (Rust crate), `dist/frontend` (React +
  TypeScript with a typed client) and `dist/contract` (OpenAPI and profile types). One source of
  types, validation on both sides (the backend has the last word), authorization declared once
  (SMART/OIDC with Keycloak; an unauthorized view action is a compile error), a clinical component
  library `@isthmos/clinical-ui` in `packages/clinical-ui`, `extern component` as escape hatch,
  generated code never edited. Architecture RFC: isthmos/rfcs#12. `view`, `api`, `interface` and
  `component` are reserved from v0.1.

### Known risks
- MUMPS precedent (domain-specific languages that isolate their community). Mitigation: generated output
  can be kept without Isthmos (normal cargo workspace and React project; isthmos/rfcs#9 FR-6).
- Software as a Medical Device (SaMD) regulation for clinical logic.
- Most production systems and national IGs are still FHIR R4: R4 support should follow v0.3 quickly.

## 3. Roadmap

Schedule (2027, about 5 h/week of human review with Claude and Codex as implementers;
generated by `.github/scripts/isthmos-roadmap-schedule.py`, which also sets project Start/Target dates).
Dates (applied 2026-12-11; no fixed windows, later milestones move as needed): Foundations
2027-01-04 → 04-02 · v0.1.0-alpha → 08-27 · v0.2.0-alpha → 11-12 · v0.3.0-alpha → 2028-02-04 ·
v0.4.0-alpha → 2028-06-16 · v0.5.0-alpha → 2028-09-29 (v0.4 and v0.5 are provisional and are
replanned after the adoption gate that closes v0.3, isthmos/isthmos#88).
The original design document is in isthmos/rfcs as `reference/design-vision.md` (non-normative).
Scaffold, CI, chapter 01, the lexer and the walking skeleton start early, in February-March 2027.
The model: 2 agent lanes, a pace per milestone, the human's 3 slots a week shared
by reviews and Human tasks, 5 business days of decision margin on critical-path RFCs. The health
specification (spec#29) runs in the v0.2 period. isthmos/.github#39 recalibrates the model with the
measured review velocity after 6 weeks of Foundations.
Public presentation and videos after v0.3.0-alpha (December 2027); first build-in-public videos
possible after v0.1.0-alpha.

| Milestone | Content |
|---|---|
| Foundations | Agent specialization (roles, protocol check, push hooks, distribution, test protection, role files), license, community files, board, governance, spec outline, MVP scope, RFC process, RFC 0009 and the Rust v0.1 target RFC |
| v0.1.0-alpha | Advisory roles and the health-primitives RFC, lightweight syntax test on chapters 01–04 (spec#37), executable sequential core: operators, if/elif/else, match, loops, collections, functions, errors, modules, stdlib (text, math, dates, console), test blocks, Rust code generation, `isthmos check/run/test`, VS Code extension, CI |
| v0.2.0-alpha | Rust v0.2 target RFC, classes, async/await with `Task[T]`, structured parallelism (window also hosts the v0.3 health specification) |
| v0.3.0-alpha | FHIR **R5** types from `hl7.fhir.r5.core`, FHIR client, `Code[ValueSet]`, profiles from installed IGs, `isthmos services`, end-to-end example running unchanged on **HAPI FHIR, Firely Server and Microsoft FHIR Server** with a national IG profile, interoperability test suite, adoption gate |
| v0.4.0-alpha | api (isthmos/isthmos#67): Rust backend, OpenAPI contract, typed TypeScript client, SMART/Keycloak authorization, audit by default; role frontend-react activated |
| v0.5.0-alpha | view (isthmos/isthmos#76): React generation, minimal clinical component library, escape hatch; success criterion: radiology pilot (scheduling and reporting) built with Isthmos, front and back |

## 4. Repositories (organization `isthmos`)

- `.github` (public since 2026-12-06) — community health files, AGENTS.md, issue forms, org profile, roadmap scripts.
- `spec` (private) — language specification (one Markdown file per chapter; output of issues).
- `rfcs` (private) — design proposals and recorded decisions.
- `isthmos` (private) — monorepo (pnpm workspaces); package list follows RFC 0009 and the Rust v0.1 target RFC.
- openEHR (advisory role, AQL backend): epic isthmos/isthmos#65 in Backlog, no milestone.
- Portable clinical logic (CQL/ELM, `@portable` rules): epic isthmos/isthmos#86, no milestone.
- Later: `tree-sitter-isthmos`, `vscode-isthmos` (if split), `registry`, `services`, `website`, `playground`.
- Role files and subagents are copied to every repository (drift-checked).
- The organization is on the GitHub **Free** plan: private repositories have no branch protection or
  rulesets. Guards are CI checks (protocol check) and local hooks (Claude Code PreToolUse, git pre-push).

Local layout: one clone per repository under the same parent folder.

## 5. Way of working: issues are the only source of truth

- Every requirement (functional and non-functional) lives in GitHub issues in the
  **"Isthmos Roadmap"** organization project. Nothing is worked on outside an issue.
- Hierarchy: Epic → Task (native sub-issues), dependencies with "blocked by".
- Each Task has: Context, Functional requirements (FR-n), Non-functional requirements,
  Acceptance criteria (AC-n), Scope, Interfaces, Dependencies, Verification commands,
  Definition of done.
- Project fields: Status (Backlog, Ready, In progress, In review, Blocked, Done), Type (Epic/Task —
  native organization issue types; "Type" is a reserved project field name),
  Executor (Agent/Human), Size (XS–L), Priority (High/Medium/Low).
- Agent loop (AGENTS.md): take a Task with Status=Ready, Executor=Agent, no open blockers → label
  `agent:working` → branch `feature/issue-<number>-<slug>` from `develop` → PR into `develop` with
  `Closes <issue>` → Status=In review, label `needs:review`. Only humans merge.
- Agent roles (epic isthmos/.github#21): orchestrator, grammar-parser, semantics-types, execution,
  qa-conformance, reviewer; advisory fhir and terminology (RFC drafts and reviews only); planned
  tooling-lsp, package-manager; openEHR excluded until an epic requires it.
- Cross-model review (Claude ↔ Codex) before human review, triggered by hand for now.
- Protected tests: a PR that touches golden or conformance tests cannot touch any other path.
- Additions an agent makes on its own initiative are marked `[MINE]` and wait for human approval
  before they are applied on GitHub or committed (AGENTS.md §3.4, §7.6).
- Learning loop: PRs have a Lessons learned section; lessons become CI checks, tests or rules.
- Priority lives only in the project field, not in issue bodies.
- Stop rule: on any ambiguity, comment the question on the issue, add `needs:human-decision`,
  set Status=Blocked and stop. Never guess.
- Design decisions only through RFCs accepted by a human. Humans move Tasks to Ready and approve merges.
- Never real patient data: synthetic data only.

## 6. Current status (2026-12-10)

Done:
- Organization `isthmos` created; four repositories created and cloned.
- Logos: official (light and dark) and GitHub avatar — arch symbol, navy `#1E3A8A` and amber
  `#F59E0B`, Python-inspired "eyes" and rounded feet, Manrope 800 wordmark,
  tagline "HEALTH INTEROPERABILITY LANGUAGE".
- Gitflow in every repository (isthmos/.github#16, #18); head branches deleted automatically on merge.
- F-AGENTS done (AGENTS.md, issue forms, PR template).
- Roadmap scripts run: issues, sub-issues, dependencies, project fields, 2027 dates.
- isthmos/.github#20 / PR #33 (in review): agent specialization epic (#21–#32), health-primitives
  RFC (rfcs#8), RFC 0009 rewritten, new schedule. First round applied on GitHub on 2026-12-09.

Pending in PR #33 (prepared in the scripts, not yet applied on GitHub):
- Split RFC 0009 into three RFCs; split the role-file task (#27) into one task per role.
- Structural rule for protected tests (#26); Lessons learned check moved to #32; Codex
  `--no-verify` limit documented (#24); Priority removed from issue bodies; stage-contracts
  principle (#30).
- Schedule with review capacity and decision margins.

Next steps:
1. Approve PR #33 and the pending application; then run `--update` and the schedule `--apply`.
2. Human tasks: license (F-LICENSE), role list and field (A-ROLES), board (F-BOARD).
3. Decide terminology sources and editions (open; resolved in the RFC that needs it).

Reference material outside the repositories:
- Full design document (Spanish, with English code) in Claude Docs:
  "Isthmos: lenguaje de programación para salud". Export it as Markdown into
  `spec/reference/design-document.md` so no agent depends on Claude chat history.
