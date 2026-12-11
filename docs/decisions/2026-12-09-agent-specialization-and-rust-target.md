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

## Design vision review (2026-12-11)

| Id | Decision |
|---|---|
| Reference document | The original design document is kept in isthmos/rfcs as `reference/design-vision.md` (task isthmos/rfcs#16), non-normative, Spanish body, personal data replaced with synthetic values; `reference/` is excluded from markdownlint. rfcs#6, rfcs#8 and rfcs#12 cite it and are blocked by rfcs#16. |
| RFC 0006 | Langium is no longer a backfilled RFC: RFC 0006 is withdrawn ("Withdrawn: decided by RFC 0009") and listed so in the RFC index; numbers are identifiers and are not reused. References to RFC 0006 point to RFC 0009 (isthmos/rfcs#7). |
| Profiles | Chapter 17 "profiles", including `conforms` (spec#38, health specification epic). Import of profiles from installed implementation guides in v0.3 (isthmos/isthmos#87, blocked by isthmos/isthmos#60); declared profiles with `profile` and `isthmos export fsh` in v0.4 (isthmos/isthmos#89, exported FSH compiles with SUSHI and passes the FHIR validator); the generated contract (isthmos/isthmos#68) depends on it. Both tasks require fhir and terminology review. The end-to-end example (isthmos/isthmos#62) narrows a resource to a national guide profile. |
| Reserved words | Full list in chapter 01 (spec#19), all reserved from v0.1. Keywords are allowed as member names after `.`, field names and named-argument names; the fhir advisor verifies the colliding FHIR R5 element names. `map[K, V]` stays the map type; the mapping declaration is `mapping`. Namespaces (`fhir`, `snomed`, … `dicom`, `hl7v2`, `gs1`) are predeclared names that cannot be redefined, not keywords. |
| Adoption risk | Generated output can be kept without Isthmos: a normal cargo workspace depending only on `isthmos-runtime`, and a normal React project for `dist/frontend` (isthmos/rfcs#9 FR-6; isthmos/isthmos#64 AC-4). |
| CQL/ELM | Epic "Portable clinical logic: CQL/ELM" (isthmos/isthmos#86), no milestone. |
| Adoption gate | Human task at the close of v0.3 (isthmos/isthmos#88): continue, redefine or stop, with metrics the human defines; it blocks the first tasks of v0.4 and v0.5. |
| Syntax test | Human task (spec#37): 3 to 5 developers try chapters 01 to 04, merged as Draft; findings are incorporated and the chapters accepted in one pull request; it blocks the grammar tasks isthmos/isthmos#32 to #37. |
| Schedule | `isthmos services` (isthmos/isthmos#61) is scheduled in the v0.2 window; the interoperability suite (isthmos/isthmos#63) depends on the client and the servers, not on the end-to-end example. v0.3 closes 2028-02-04; recalibration (isthmos/.github#39) adjusts the dates. |

## FHIR version support (2026-12-11)

| Id | Decision |
|---|---|
| Versions | R5 by default, R4 supported, ready for R6 (experimental while in ballot). RFC isthmos/rfcs#18, in the v0.2 period; chapters 10 and 17 depend on it. It states whether R4B (4.3.0) is supported and why. |
| Project version | Determined by the installed guides; R5 without guides. Guides of different versions in one project are an error as an initial rule, presented as an open decision; the RFC documents a national R4 guide project that sends an IPS in R5, resolved by explicit conversion. |
| Types | Versioned (`fhir.r4.*`, `fhir.r5.*`); `fhir.*` is the alias for the project's version; mixing versions is a compile error. Generated from packages without version-specific logic (R4 types: isthmos/isthmos#92). |
| Conversion | Always explicit, declared functions backed by the HL7 cross-version maps. Epic isthmos/isthmos#91, no milestone. |
| R6 | Epic isthmos/isthmos#90, no milestone. |
| v0.3 | Client for R5 and R4, version read from the CapabilityStatement; profiles from R4 and R5 guides; the end-to-end example may use an R4 national guide; interoperability suite: R5 on three servers, R4 on HAPI FHIR only. |
| Pilot | isthmos/isthmos#84 records the FHIR version of the guide; the pilot (isthmos/isthmos#85) runs entirely in that version, scheduling included, so it needs no conversion. |
| Advisory review | fhir review mandatory on the RFC and on the types, profiles and client tasks. |
| Schedule | v0.2 closes 2027-11-19 and v0.3 2028-02-11 (one week later each). |

## Pending human decision

- Terminology sources and editions (D8).
