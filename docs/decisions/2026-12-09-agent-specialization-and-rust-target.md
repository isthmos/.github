# Decisions: agent specialization and Rust target (2026-12-09 and 2026-12-10)

Summary of the approved proposal (v3) and of the review of isthmos/.github#33. Not authoritative:
the issues and accepted RFCs win on any difference (AGENTS.md §1).

## Decided

| Id | Decision |
|---|---|
| Rust target | Isthmos transpiles to Rust from the alpha onwards. |
| Epic | A new epic, "Agent specialization and learning loop" (isthmos/.github#21), separate from #6, plus a permanent "Protocol maintenance" epic created by #29. |
| D1 Roles | Active: orchestrator, grammar-parser, semantics-types, execution, qa-conformance, reviewer. Advisory fhir and terminology: RFC drafts and reviews only, activated for the RFC "Health primitives in the core type system" (isthmos/rfcs#8, v0.1). Planned: tooling-lsp, package-manager. openEHR excluded until an epic requires it. One issue per role file. |
| D2 Distribution | AGENTS.md, CLAUDE.md, issue forms, PR template and hooks are copied by normal PRs; a CI drift check detects differences. No GitHub App, no secrets. |
| D3 Cross-model review | Claude ↔ Codex review before human review, triggered by hand for now; recorded in the PR body. |
| D4 Enforcement | Free plan: no branch protection on private repositories. CI checks, plus a Claude Code PreToolUse hook and a git pre-push hook that block pushes to `develop` and `main` and `gh pr merge`. Known limit: other agents (Codex) can use `git push --no-verify`. |
| D5 Stage contracts | One RFC, "Compiler stage contracts". Principle: compiler passes are pure functions over a simple data representation, separate from the Langium AST. |
| D6 Rust RFCs | RFC 0009 (isthmos/rfcs#7) decides only the compiler and LSP implementation language and blocks only C-SCAFFOLD. A second RFC covers the v0.1 mapping, runtime, cargo pipeline and diagnostics; it blocks the execution role and rfcs#8. A third covers the v0.2 mapping (inheritance, async) in milestone v0.2. A fourth, "Diagnostics for generated Rust", is blocked by the v0.1 target RFC and blocks code generation (2026-12-10). The human leans toward TypeScript/Langium emitting Rust; the decision is taken in RFC 0009. |
| rust-anything | Evaluated and rejected (2026-12-10): too young (created 2026-11-16, five major versions in under four weeks); Langium AST passes cannot be bridged function by function; equivalence only on recorded cases; MIT only; concentrated maintenance; its `setup` rewrites agent configuration. Principle kept: any future migration uses the golden and conformance suites as the equivalence oracle. |
| D7 Orchestrator | May create Tasks only in Backlog; only humans move them to Ready. |
| D8 Terminology | Sources and editions (SNOMED CT edition, ICD-10 WHO or national modification, ICD-11, LOINC version) stay open, to be resolved in the RFC that needs them. |
| D9 spec#29 | Stays in milestone v0.3.0-alpha, scheduled in the v0.2 window so it finishes before isthmos#57 starts. |
| D10 Priorities | Tier 1 in Foundations blocks the compiler (roles, protocol check, distribution, hooks, test protection, role files, Rust RFCs). Tier 2 starts as a minimum version and matures in v0.1 (cross-model review, Lessons learned, `contract-change`). |
| Protected tests | Structural rule: a PR that touches protected test paths cannot touch any other path. No role- or label-based exception, because a single shared account cannot verify them. |
| [MINE] rule | Additions an agent makes on its own initiative are proposed and approved before they are applied on GitHub or committed (AGENTS.md §3.4, §7.6). First lesson learned, recorded on isthmos/.github#29. |
| Priority | Lives only in the project field; issue bodies no longer repeat it. |
| Schedule | No fixed windows: each milestone has a pace (Foundations 2 business days per size unit) and later milestones move as needed. The human has 3 slots a week shared by reviews and Human tasks; 5 business days of decision margin on critical-path RFCs; Done items are left out. v0.3.0-alpha ends in January 2028 (accepted 2026-12-10). A recalibration task with the measured review velocity runs after 6 weeks of Foundations. |
| Role distribution | Role files and subagents are copied to spec, rfcs and isthmos by each role task with the mechanism of the distribution task, and the drift check covers them. |
| Advisory roles | Known limit: CI validates an advisory role by what the PR declares; one shared account cannot prove it. |
| Code generation | The compiler scaffold no longer creates the runtime and code generation packages; code generation to Rust creates them after the v0.1 target RFC is accepted. |
| Attribution | PR bodies declare the model and the role in an Agent section, with no generic attribution lines such as "Generated with …" (2026-12-10). |
| Public governance | Management of this epic stays public in isthmos/.github (2026-12-10). |
| Spec order | Chapters 03, 04 and 05 are blocked by chapter 02 (type system). |
| Data access | Chapter 14 defines data access as an abstraction with backends; SQL on FHIR is the first. AQL moves to the epic "openEHR capabilities" (Backlog, no milestone, v0.4 or later), with an openehr advisory role in draft and review mode. |
| Early compiler work | Scaffold, CI, chapter 01, the indentation lexer and a walking skeleton (.isthmos → Rust → cargo run) start as soon as their blockers are done; code generation builds on the skeleton. |

## Scope change (2026-12-11)

| Id | Decision |
|---|---|
| view and api | class, interface, concurrency, api and view are kept. Core and backend in Rust; view compiles to React. `isthmos build` writes `dist/backend`, `dist/frontend` and `dist/contract`. Architecture RFC isthmos/rfcs#12 (Foundations, design only); rfcs#8 and the stage contracts RFC take it into account. |
| Reserved words | `view`, `api`, `interface` and `component` are reserved in chapter 01 from v0.1. |
| RFC 0009 | Evaluation criterion added: two code generation backends, Rust and React/TSX. |
| Standard I/O | RFC isthmos/rfcs#13 in v0.2 (in v0.1 it moved the milestone a week); implementation isthmos/isthmos#66. |
| v0.4 and v0.5 | v0.4.0-alpha api (isthmos/isthmos#67), v0.5.0-alpha view (isthmos/isthmos#76). Their tasks are provisional and replanned when v0.3 closes. |
| Clinical components | `@isthmos/clinical-ui` lives in the monorepo, in `packages/clinical-ui`, with its own version and public API; its license is a Human task (isthmos/isthmos#78). |
| frontend-react | Role activated in v0.4, after the React/TS target RFC and before the typed client; owns the React/TS generator, the typed client and the library (isthmos/.github#40). |
| Advisory review | fhir and terminology review is mandatory on the contract, both-sides validation, the ValueSet picker, the SDC renderer and the pilot. |
| Radiology pilot | Reports follow the HL7 FHIR Medical Imaging Reports Implementation Guide for Costa Rica (in design), pinned by a Human task (isthmos/isthmos#84); plan B: FHIR R5 base resources with profiles declared in Isthmos. Scheduling uses Appointment, Schedule, Slot and ServiceRequest. |
| Schedule | v0.1.0-alpha closes 2027-08-27 (accepted 2026-12-11). |

## Later decisions

- [Design vision review (2026-12-11)](2026-12-11-design-vision-review.md)
- [FHIR version support (2026-12-11)](2026-12-11-fhir-version-support.md)

## Pending human decision

- Terminology sources and editions (D8).
