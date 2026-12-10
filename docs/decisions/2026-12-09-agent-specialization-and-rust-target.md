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
| D6 Rust RFCs | RFC 0009 (isthmos/rfcs#7) decides only the compiler and LSP implementation language and blocks only C-SCAFFOLD. A second RFC covers the v0.1 mapping, runtime, cargo pipeline and diagnostics; it blocks the execution role and rfcs#8. A third covers the v0.2 mapping (inheritance, async) in milestone v0.2. The human leans toward TypeScript/Langium emitting Rust; the decision is taken in RFC 0009. |
| rust-anything | Evaluated and rejected (2026-12-10): too young (created 2026-11-16, five major versions in under four weeks); Langium AST passes cannot be bridged function by function; equivalence only on recorded cases; MIT only; concentrated maintenance; its `setup` rewrites agent configuration. Principle kept: any future migration uses the golden and conformance suites as the equivalence oracle. |
| D7 Orchestrator | May create Tasks only in Backlog; only humans move them to Ready. |
| D8 Terminology | Sources and editions (SNOMED CT edition, ICD-10 WHO or national modification, ICD-11, LOINC version) stay open, to be resolved in the RFC that needs them. |
| D9 spec#29 | Stays in milestone v0.3.0-alpha, scheduled in the v0.2 window so it finishes before isthmos#57 starts. |
| D10 Priorities | Tier 1 in Foundations blocks the compiler (roles, protocol check, distribution, hooks, test protection, role files, Rust RFCs). Tier 2 starts as a minimum version and matures in v0.1 (cross-model review, Lessons learned, `contract-change`). |
| Protected tests | Structural rule: a PR that touches protected test paths cannot touch any other path. No role- or label-based exception, because a single shared account cannot verify them. |
| [MINE] rule | Additions an agent makes on its own initiative are proposed and approved before they are applied on GitHub or committed (AGENTS.md §3.4, §7.6). First lesson learned, recorded on isthmos/.github#29. |
| Priority | Lives only in the project field; issue bodies no longer repeat it. |
| Schedule | Windows: Foundations 2027-01-04 → 03-05, v0.1 03-08 → 07-30, v0.2 08-02 → 09-24, v0.3 09-27 → 12-10. Compiler blockers first. The schedule models human review capacity and a decision margin for critical RFCs. |

## Pending human decision

- Review capacity (`REVIEWS_PER_WEEK`) and decision margin (`DECISION_MARGIN`) values in
  `scripts/isthmos-roadmap-schedule.py`.
- Terminology sources and editions (D8).
