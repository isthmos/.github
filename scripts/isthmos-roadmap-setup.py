#!/usr/bin/env python3
"""
Isthmos — agent-ready roadmap setup.

Creates, in the GitHub organization "isthmos":
  * labels (type, area, coordination) in every repository
  * milestones in every repository
  * native organization issue types (Epic, Task) on every issue; the project's
    built-in Type field shows them ("Type" is reserved for issue types)
  * Project fields: Executor, Size, Priority
  * Epics and Tasks as issues, each task written as a complete, verifiable
    specification an agent can execute without outside context
  * native sub-issue links (epic -> task) and "blocked by" dependencies
  * every issue added to the "Isthmos Roadmap" project with its fields set

Everything the agents need lives in the issues. Nothing is kept outside them.

Requirements
  * gh CLI authenticated with the "project" scope:   gh auth refresh -s project
  * "admin:org" scope too, only if the Epic issue type must be created:
      gh auth refresh -s admin:org
  * repositories .github, spec, rfcs, isthmos already created
  * project "Isthmos Roadmap" already created in the organization
  * recommended: in the project UI, set the Status options to
      Backlog, Ready, In progress, In review, Blocked, Done
    (new issues are set to Backlog when that option exists)

Safe to re-run: every issue carries a hidden key; existing ones are skipped.
"""

import json
import subprocess
import sys

ORG = "isthmos"
PROJECT = "Isthmos Roadmap"
REPOS = [".github", "spec", "rfcs", "isthmos"]

# ----------------------------------------------------------------- helpers

def gh(*args, check=True, input_text=None):
    result = subprocess.run(["gh", *args], capture_output=True, text=True, input=input_text)
    if check and result.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args[:4])} …\n{result.stderr.strip()}")
    return result.stdout.strip()


def gh_json(*args):
    out = gh(*args)
    return json.loads(out) if out else None


def warn(message):
    print(f"    ! {message}", file=sys.stderr)

# ------------------------------------------------------------------ labels

LABELS = [
    ("type:epic", "0F1B3D", "Capability grouping several tasks"),
    ("type:feature", "1E3A8A", "New capability"),
    ("type:spec", "3B82F6", "Language specification work"),
    ("type:rfc", "6366F1", "Design proposal or decision record"),
    ("type:chore", "94A3B8", "Setup, tooling, maintenance"),
    ("type:bug", "DC2626", "Something is not working"),
    ("type:docs", "0EA5E9", "Documentation"),
    ("area:grammar", "F59E0B", "Parser, lexer, syntax"),
    ("area:types", "D97706", "Type system"),
    ("area:validation", "B45309", "Semantic checks"),
    ("area:runtime", "0891B2", "Code generation and execution"),
    ("area:stdlib", "0E7490", "Standard library"),
    ("area:concurrency", "0369A1", "Async, tasks, parallelism"),
    ("area:fhir", "EA580C", "HL7 FHIR namespace"),
    ("area:terminology", "C2410C", "SNOMED, LOINC, ICD, ValueSets"),
    ("area:cli", "0F766E", "isthmos command"),
    ("area:lsp", "0D9488", "Language server and editors"),
    ("area:packages", "14B8A6", "Package manager and registry"),
    ("area:security", "7C3AED", "Security, audit, consent, auth"),
    ("area:governance", "64748B", "License, community, process"),
    ("area:ci", "475569", "Continuous integration"),
    ("agent:working", "22D3EE", "An agent is working on this issue"),
    ("needs:human-decision", "E11D48", "Blocked until a human answers in the issue"),
    ("needs:review", "A855F7", "Pull request ready for human review"),
    ("good first issue", "22C55E", "Good for newcomers"),
]

MILESTONES = [
    ("Foundations", "Repositories, license, community files, agent protocol, spec outline and MVP scope"),
    ("v0.1.0-alpha", "Executable sequential core: operators, control flow, loops, collections, functions, errors, modules, tests, isthmos run"),
    ("v0.2.0-alpha", "Classes and concurrency: classes and modifiers, async / await with Task[T], structured parallelism"),
    ("v0.3.0-alpha", "First health capabilities: fhir R5 namespace, Code[ValueSet], isthmos services, tested against HAPI FHIR, Firely Server and Microsoft FHIR Server"),
]

ISSUE_TYPES = {
    "Epic": ("Capability grouping several tasks", "purple"),
    "Task": ("A specific piece of work", "yellow"),
}

PROJECT_FIELDS = {
    "Executor": ["Agent", "Human"],
    "Size": ["XS", "S", "M", "L"],
    "Priority": ["High", "Medium", "Low"],
}

# --------------------------------------------------- shared requirements

COMMON_DOD = [
    "Pull request references this issue with `Closes <issue>` and changes nothing outside the scope of this issue.",
    "Every ambiguity was raised as a comment on this issue with the `needs:human-decision` label; nothing was guessed.",
    "No real patient data anywhere (code, tests, fixtures, examples): synthetic data only.",
    "Progress notes and decisions are recorded as comments on this issue.",
]

REPO_DOD = {
    ".github": ["Files render correctly on GitHub and every link resolves."],
    "spec": [
        "Chapter is linked from the specification README table of contents.",
        "Every code example is fully and explicitly typed and uses descriptive identifiers.",
        "Open questions are filed as new issues, not left as TODOs in the text.",
    ],
    "rfcs": ["RFC follows the template, has a status, and is listed in the RFC index."],
    "isthmos": [
        "`pnpm build`, `pnpm lint` and `pnpm test` pass locally and in CI.",
        "New behavior is covered by tests (parser, validator or end-to-end as relevant).",
        "No new runtime dependency without an accepted RFC.",
        "CHANGELOG.md has an entry under Unreleased.",
    ],
}

REPO_NFR = {
    "isthmos": [
        "TypeScript strict mode; supported on the current Node.js LTS.",
        "Diagnostics include file, line and column, and suggest a fix when one is known.",
        "Output is deterministic: the same input always produces the same output.",
    ],
    "spec": ["Written in English, normative language uses MUST / SHOULD / MAY (RFC 2119)."],
}

VERIFY = {
    "isthmos": "pnpm install && pnpm build && pnpm lint && pnpm test",
    "spec": "Review the rendered Markdown on GitHub; run `npx markdownlint-cli2 \"**/*.md\"`.",
    "rfcs": "Review the rendered Markdown on GitHub; run `npx markdownlint-cli2 \"**/*.md\"`.",
    ".github": "Open the rendered files on GitHub and check every link.",
}

# ------------------------------------------------------------------ issues
# Each item: key, kind (epic|task), repo, milestone, title, labels,
# executor, size, priority, parent (epic key), blocked_by (keys),
# and the specification sections.

ITEMS = []


def epic(key, repo, milestone, title, labels, goal, scope, exit_criteria, priority="High"):
    ITEMS.append(dict(key=key, kind="epic", repo=repo, milestone=milestone, title=title,
                      labels=["type:epic", *labels], executor="Human", size=None,
                      priority=priority, parent=None, blocked_by=[],
                      goal=goal, scope=scope, exit_criteria=exit_criteria))


def task(key, repo, milestone, parent, title, labels, *, context, fr, ac,
         nfr=(), scope_in=(), scope_out=(), interfaces=(), blocked_by=(),
         executor="Agent", size="M", priority="Medium", verify=None):
    ITEMS.append(dict(key=key, kind="task", repo=repo, milestone=milestone, title=title,
                      labels=list(labels), executor=executor, size=size, priority=priority,
                      parent=parent, blocked_by=list(blocked_by), context=context,
                      fr=list(fr), nfr=list(nfr), ac=list(ac), scope_in=list(scope_in),
                      scope_out=list(scope_out), interfaces=list(interfaces), verify=verify))


# ===================================================== Foundations

epic("E-FOUND", ".github", "Foundations",
     "Epic: Project foundations and agent protocol", ["area:governance"],
     goal="Give humans and agents one shared, written way of working before any code is written.",
     scope=["License and community health files", "Agent protocol, issue forms and PR template",
            "Project board configuration", "Governance and legal home"],
     exit_criteria=["Every repository has a license, AGENTS.md and issue forms",
                    "Project board has the agreed statuses and fields",
                    "An agent can pick a Ready task and deliver a PR following the protocol"])

task("F-LICENSE", ".github", "Foundations", "E-FOUND",
     "Add Apache-2.0 license to all repositories", ["type:chore", "area:governance"],
     executor="Human", size="XS", priority="High",
     context="Apache-2.0 is chosen for its explicit patent grant, common in health and institutional settings.",
     fr=["FR-1: LICENSE file with the Apache-2.0 text exists in .github, spec, rfcs and isthmos.",
         "FR-2: Each README has a License section naming Apache-2.0."],
     ac=["AC-1: GitHub shows 'Apache-2.0' in the sidebar of the four repositories."],
     scope_out=["Contributor License Agreement (separate decision)"])

task("F-COMMUNITY", ".github", "Foundations", "E-FOUND",
     "Add CONTRIBUTING, CODE_OF_CONDUCT and SECURITY policies", ["type:docs", "area:governance"],
     size="S", priority="High", blocked_by=["F-LICENSE"],
     context="Organization-wide community health files live in the .github repository and apply to every repository that has none of its own.",
     fr=["FR-1: CONTRIBUTING.md explains: issues are the only source of requirements, the Status flow, the Gitflow branching model (`main`, `develop`, `feature/issue-<number>-<slug>`, `release/*`, `hotfix/*`), Conventional Commits, and that every PR closes an issue.",
         "FR-2: CODE_OF_CONDUCT.md uses Contributor Covenant 2.1 with a contact address placeholder `conduct@isthmos.org`.",
         "FR-3: SECURITY.md asks for private vulnerability reports through GitHub Security Advisories and forbids real patient data (PHI) in issues, PRs and logs."],
     ac=["AC-1: The three files exist at the root of the .github repository.",
         "AC-2: CONTRIBUTING.md links to AGENTS.md and to the Isthmos Roadmap project."],
     interfaces=["CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "SECURITY.md"])

task("F-AGENTS", ".github", "Foundations", "E-FOUND",
     "Write the agent protocol (AGENTS.md), issue forms and PR template", ["type:docs", "area:governance"],
     size="M", priority="High",
     context="Agents work only from issues. This document is the contract every agent follows and is copied into each repository by that repository's first task.",
     fr=["FR-1: AGENTS.md defines the work loop: pick a Task with Status=Ready, Executor=Agent and no open blockers; add label `agent:working`; set Status=In progress; create branch `feature/issue-<number>-<slug>` from `develop` (Gitflow); implement only the issue scope; open a PR into `develop` with `Closes <issue>`; set Status=In review and label `needs:review`.",
         "FR-2: AGENTS.md defines the stop rule: on any ambiguity or missing requirement the agent comments a precise question on the issue, adds `needs:human-decision`, sets Status=Blocked and stops.",
         "FR-3: AGENTS.md states that requirements come only from the issue body and comments, its parent epic and accepted RFCs; nothing else is authoritative.",
         "FR-4: AGENTS.md lists the mandatory sections of a Task (Context, Functional requirements, Non-functional requirements, Acceptance criteria, Scope, Interfaces, Dependencies, Verification, Definition of done).",
         "FR-5: CLAUDE.md contains a single line pointing to AGENTS.md.",
         "FR-6: Issue forms in .github/ISSUE_TEMPLATE: `task.yml` (all Task sections as required fields), `epic.yml`, `rfc.yml`, `bug.yml`; `config.yml` disables blank issues.",
         "FR-7: Default pull request template with: linked issue, summary, acceptance criteria checklist copied from the issue, verification output."],
     nfr=["NFR-1: AGENTS.md is under 300 lines and written as imperative rules, not prose."],
     ac=["AC-1: Opening a new issue in any repository offers only the four forms.",
         "AC-2: A Task created from `task.yml` contains every section listed in FR-4.",
         "AC-3: AGENTS.md covers the work loop, the stop rule and the source-of-truth rule."],
     interfaces=["AGENTS.md", "CLAUDE.md", ".github/ISSUE_TEMPLATE/*.yml", ".github/pull_request_template.md"])

task("F-BOARD", ".github", "Foundations", "E-FOUND",
     "Configure the Isthmos Roadmap project board", ["type:chore", "area:governance"],
     executor="Human", size="S", priority="High",
     context="The project is the work queue for agents and humans.",
     fr=["FR-1: Status options: Backlog, Ready, In progress, In review, Blocked, Done.",
         "FR-2: Views: Board by Status (Tasks only), Table grouped by Milestone, Roadmap by Milestone, 'Agent queue' filtered to Status=Ready and Executor=Agent.",
         "FR-3: Workflows: item closed sets Status=Done; pull request merged sets Status=Done."],
     ac=["AC-1: The four views exist and the Agent queue shows only Ready agent tasks."])

task("F-GOVERNANCE", ".github", "Foundations", "E-FOUND",
     "Decide legal home and governance model", ["type:rfc", "area:governance"],
     executor="Human", size="S", priority="Medium",
     context="Isthmos may be hosted by Meddyg, personally, or by a dedicated legal entity. The decision affects trademark, copyright holder and contribution terms.",
     fr=["FR-1: Legal owner decided and recorded in this issue.",
         "FR-2: GOVERNANCE.md describes maintainers, how RFCs are accepted and who approves Ready status and merges.",
         "FR-3: Trademark availability of 'Isthmos' checked and recorded."],
     ac=["AC-1: GOVERNANCE.md exists in the .github repository."])

task("F-PROFILE", ".github", "Foundations", "E-FOUND",
     "Write organization profile README", ["type:docs", "area:governance"],
     size="XS", priority="Low", blocked_by=["F-AGENTS"],
     context="profile/README.md is shown on github.com/isthmos only when the .github repository is public (planned for the first beta).",
     fr=["FR-1: profile/README.md with logo, one-line pitch ('A programming language for health interoperability'), status (pre-beta), links to spec, RFCs and the roadmap."],
     ac=["AC-1: Renders correctly in the repository view."],
     interfaces=["profile/README.md"])

epic("E-SPECBASE", "spec", "Foundations",
     "Epic: Specification structure and MVP scope", ["type:spec"],
     goal="Have a specification skeleton and an agreed v0.1 scope that every later task can reference.",
     scope=["Specification layout and writing conventions", "Definition of the v0.1 language subset"],
     exit_criteria=["README table of contents with all chapters", "Merged MVP scope document"])

task("S-OUTLINE", "spec", "Foundations", "E-SPECBASE",
     "Create specification structure, conventions and AGENTS.md", ["type:spec"],
     size="S", priority="High", blocked_by=["F-AGENTS"],
     context="The specification is the output of issues, one Markdown file per chapter.",
     fr=["FR-1: README.md with purpose, status and a table of contents.",
         "FR-2: Chapter files (headings only): 01-lexical-structure, 02-types, 03-operators-and-control-flow, 04-functions, 05-errors-and-contracts, 06-modules, 07-testing, 08-classes, 09-concurrency, 10-standard-namespaces, 11-audit-provenance-consent, 12-packages, 13-authorization, 14-data-access.",
         "FR-3: CONVENTIONS.md: code examples always fully typed, no single-letter identifiers, English keywords, RFC 2119 wording.",
         "FR-4: Copy AGENTS.md and CLAUDE.md from the .github repository."],
     ac=["AC-1: All 14 chapter files exist and are linked from README.md.",
         "AC-2: AGENTS.md is identical to the one in .github."],
     interfaces=["README.md", "CONVENTIONS.md", "chapters/*.md", "AGENTS.md", "CLAUDE.md"])

task("S-MVP", "spec", "Foundations", "E-SPECBASE",
     "Define the v0.1.0-alpha language subset", ["type:spec"],
     size="S", priority="High", blocked_by=["S-OUTLINE"],
     context="v0.1 is an executable, sequential core. Classes and concurrency come in v0.2, health namespaces in v0.3.",
     fr=["FR-1: MVP.md lists in scope: let / const with explicit types; basic types; T?, list[T], nonempty[T], map[K, V], set[T]; arithmetic, comparison, logical (and / or / not), membership (in) and string operators; if / elif / else; match (exhaustive); for … in, while, break, continue, return; function with typed parameters and return type, `-> none`, typed anonymous functions; error / raises / try / except / finally / raise; require / ensure; import between files; minimal stdlib (text, math, dates, console); test blocks with expect; `isthmos check`, `isthmos run`, `isthmos test`.",
         "FR-2: MVP.md lists out of scope with the target version of each item."],
     ac=["AC-1: Every in-scope item maps to at least one Task in milestone v0.1.0-alpha (link the issues)."],
     interfaces=["MVP.md"])

epic("E-RFC", "rfcs", "Foundations",
     "Epic: RFC process and recorded decisions", ["type:rfc", "area:governance"],
     goal="Every design decision is written down with its reasoning so humans and agents can rely on it.",
     scope=["RFC process and template", "Backfill of decisions already taken"],
     exit_criteria=["RFC 0000 accepted", "Existing decisions recorded as accepted RFCs"])

task("R-PROCESS", "rfcs", "Foundations", "E-RFC",
     "Define RFC process and template (RFC 0000)", ["type:rfc", "area:governance"],
     size="S", priority="High", blocked_by=["F-AGENTS"],
     context="RFCs are the only way to change language design. Agents may draft RFCs; only humans accept them.",
     fr=["FR-1: 0000-rfc-process.md defines when an RFC is required (any change to syntax, semantics, standard namespaces, security model or runtime target) and when a normal issue is enough.",
         "FR-2: template.md with sections: Summary, Motivation, Design, Examples (fully typed), Alternatives, Unresolved questions, Decision.",
         "FR-3: States: Draft, Discussion, Accepted, Rejected, Implemented; README.md index table.",
         "FR-4: Copy AGENTS.md and CLAUDE.md from the .github repository."],
     ac=["AC-1: README.md lists RFC 0000 with status Accepted after human approval."],
     interfaces=["README.md", "template.md", "text/0000-rfc-process.md", "AGENTS.md", "CLAUDE.md"])

task("R-BACKFILL", "rfcs", "Foundations", "E-RFC",
     "Record design decisions already taken as accepted RFCs", ["type:rfc"],
     size="M", priority="Medium", blocked_by=["R-PROCESS"],
     context="Decisions were taken during the design phase and must be traceable before implementation starts.",
     fr=["FR-1: One RFC each, status Accepted pending human approval: 0001 Python-like indentation with English keywords; 0002 explicit types everywhere and no single-letter identifiers; 0003 compact type notation (T?, list[T], map[K, V], Code[ValueSet]); 0004 `function` for free functions and `method` in classes, no dunder methods; 0005 try / except / finally and compiler-checked `raises`; 0006 Langium for parser and language server; 0007 canonical data model that maps to FHIR and openEHR without depending on either; 0008 IHE transaction scopes alongside SMART v2 scopes.",
         "FR-2: Each RFC includes at least one fully typed example and the alternatives that were rejected."],
     ac=["AC-1: Eight RFC files exist and are listed in the index."],
     interfaces=["text/0001-*.md … text/0008-*.md", "README.md"])

# ===================================================== v0.1.0-alpha

epic("E-SPEC01", "spec", "v0.1.0-alpha",
     "Epic: Core language specification (v0.1)", ["type:spec"],
     goal="Normative description of every v0.1 feature, precise enough for agents to implement and test.",
     scope=["Lexical structure, types, operators and control flow, functions, errors and contracts, modules, testing"],
     exit_criteria=["Chapters 01–07 merged", "Every rule has at least one valid and one invalid example"])

SPEC_CHAPTERS = [
    ("S-LEX", "Chapter 01: lexical structure and syntax", "area:grammar",
     ["FR-1: Indentation rules (spaces only, 4 per level, tabs are an error), line continuation, comments, literals (integer, decimal, text, boolean, none, date and datetime), identifiers and the full reserved keyword list.",
      "FR-2: File extension `.isthmos` and MIME type `text/x-isthmos`."]),
    ("S-TYPES", "Chapter 02: type system (v0.1 subset)", "area:types",
     ["FR-1: Mandatory type annotations on every declaration, parameter and return type; no implicit any.",
      "FR-2: Basic types and the compact notation T?, list[T], nonempty[T], map[K, V], set[T]; assignability and none-safety rules.",
      "FR-3: Typed anonymous functions `function(name: T) -> R: …`."]),
    ("S-FLOW", "Chapter 03: operators and control flow", "area:grammar",
     ["FR-1: Precedence and associativity table for arithmetic, comparison, logical (and / or / not), membership (in) and text operators.",
      "FR-2: if / elif / else, match with typed bindings and exhaustiveness, for … in, while, break, continue, return."]),
    ("S-FUNC", "Chapter 04: functions", "area:types",
     ["FR-1: `function` declarations, parameters, defaults, named arguments, `-> none`, recursion.",
      "FR-2: Visibility of top-level functions across modules."]),
    ("S-ERR", "Chapter 05: errors and contracts", "area:types",
     ["FR-1: `error Name(field: T)` declarations, `raise`, `raises` in signatures checked by the compiler, try / except / finally.",
      "FR-2: `require` (preconditions) and `ensure` (postconditions) and the error raised when they fail."]),
    ("S-MOD", "Chapter 06: modules and imports", "area:grammar",
     ["FR-1: One file is one module; `import` syntax; selective imports; circular imports are an error."]),
    ("S-TEST", "Chapter 07: testing", "area:grammar",
     ["FR-1: `test \"description\":` blocks, `expect` assertions, `expect … raises ErrorName`, discovery rules for `isthmos test`."]),
]
for key, title, area, fr in SPEC_CHAPTERS:
    task(key, "spec", "v0.1.0-alpha", "E-SPEC01", title, ["type:spec", area],
         size="M", priority="High", blocked_by=["S-MVP", "R-BACKFILL"],
         context="Normative chapter for the v0.1 subset defined in MVP.md, consistent with accepted RFCs 0001–0005.",
         fr=fr,
         ac=["AC-1: Every rule has a valid and an invalid fully typed example.",
             "AC-2: No contradiction with accepted RFCs; any conflict is raised as `needs:human-decision`."])

task("R-RUNTIME", "rfcs", "v0.1.0-alpha", "E-RFC",
     "RFC 0009: TypeScript target for alpha, Rust for production", ["type:rfc", "area:runtime"],
     size="S", priority="High", blocked_by=["R-PROCESS"],
     context="The alpha needs fast iteration; Langium and the team are TypeScript-based. Production packaging (Rust, Docker) comes later.",
     fr=["FR-1: RFC describing transpilation to TypeScript executed on Node.js for all alpha versions, and Rust code generation with Docker packaging as the production target.",
         "FR-2: Defines the runtime boundary: a small `@isthmos/runtime` package so the target can change without changing language semantics."],
     ac=["AC-1: RFC merged with status Accepted after human approval."],
     interfaces=["text/0009-runtime-target.md"])

epic("E-COMPILER", "isthmos", "v0.1.0-alpha",
     "Epic: Compiler foundation", ["area:grammar", "area:ci"],
     goal="A Langium monorepo with CI where every later task can add grammar, validation and code generation.",
     scope=["Monorepo scaffold", "Indentation-aware lexer", "Continuous integration"],
     exit_criteria=["`pnpm test` runs in CI on every pull request", "Indentation-based blocks parse"])

task("C-SCAFFOLD", "isthmos", "v0.1.0-alpha", "E-COMPILER",
     "Scaffold the monorepo with Langium and pnpm workspaces", ["type:chore", "area:grammar"],
     size="M", priority="High", blocked_by=["F-AGENTS", "R-RUNTIME"],
     context="Base for every compiler task (RFC 0006 Langium, RFC 0009 TypeScript target).",
     fr=["FR-1: pnpm workspace with packages: `language` (grammar, AST, validators), `cli`, `lsp`, `runtime`, `codegen-ts`, and `vscode-extension`.",
         "FR-2: Langium generated from `yo langium`, reorganized into the packages above; grammar file `packages/language/src/isthmos.langium`.",
         "FR-3: Vitest configured in every package; ESLint and Prettier at the root.",
         "FR-4: Copy AGENTS.md and CLAUDE.md from the .github repository; README with build and test commands."],
     ac=["AC-1: `pnpm install && pnpm build && pnpm test` succeeds on a clean clone.",
         "AC-2: A placeholder grammar parses an empty `.isthmos` file without errors."],
     interfaces=["package.json", "pnpm-workspace.yaml", "packages/*", "AGENTS.md", "CLAUDE.md"])

task("C-CI", "isthmos", "v0.1.0-alpha", "E-COMPILER",
     "CI: build, lint and test with GitHub Actions", ["type:chore", "area:ci", "good first issue"],
     size="S", priority="High", blocked_by=["C-SCAFFOLD"],
     context="Agents rely on CI as the objective signal that a task is done.",
     fr=["FR-1: Workflow runs on push and pull_request: pnpm install (frozen lockfile), build, lint, test.",
         "FR-2: Caches the pnpm store; fails the PR on any step failure."],
     nfr=["NFR-1: Total run time under 5 minutes for the scaffold."],
     ac=["AC-1: A PR with a failing test shows a red check; a clean PR shows green."],
     interfaces=[".github/workflows/ci.yml"])

task("C-INDENT", "isthmos", "v0.1.0-alpha", "E-COMPILER",
     "Indentation-sensitive lexer (INDENT / DEDENT tokens)", ["type:feature", "area:grammar"],
     size="M", priority="High", blocked_by=["C-SCAFFOLD", "S-LEX"],
     context="Python-like blocks (RFC 0001). Langium needs a custom token builder to emit INDENT and DEDENT.",
     fr=["FR-1: Custom token builder emits INDENT / DEDENT according to chapter 01.",
         "FR-2: Tabs in indentation produce a diagnostic; inconsistent dedent produces a diagnostic."],
     ac=["AC-1: Nested blocks of depth 3 parse correctly (parser test).",
         "AC-2: A file indented with a tab reports an error at the exact line and column."],
     interfaces=["packages/language/src/indentation-token-builder.ts", "packages/language/src/isthmos-module.ts"])

epic("E-GRAMMAR", "isthmos", "v0.1.0-alpha",
     "Epic: Core grammar (v0.1)", ["area:grammar"],
     goal="Parse every v0.1 construct into a typed AST.",
     scope=["Declarations, functions, operators, control flow, collections, errors, modules, tests"],
     exit_criteria=["Every construct in MVP.md parses", "Parser tests cover valid and invalid input"])

GRAMMAR = [
    ("G-DECL", "Grammar: let / const declarations with explicit types", ["S-TYPES"],
     ["FR-1: `let name: Type = value` and `const name: Type = value`; type annotation mandatory in the grammar.",
      "FR-2: Type expressions: named types, T?, list[T], nonempty[T], map[K, V], set[T]."]),
    ("G-FUNC", "Grammar: functions with typed parameters and return type", ["S-FUNC"],
     ["FR-1: `function name(parameter: Type, …) -> ReturnType:` with an indented body; `-> none`.",
      "FR-2: Default values and named arguments at call sites; typed anonymous functions as expressions."]),
    ("G-OPS", "Grammar: operators with precedence", ["S-FLOW"],
     ["FR-1: All operators of chapter 03 with the exact precedence and associativity table.",
      "FR-2: Parenthesized expressions, calls, member access, indexing."]),
    ("G-FLOW", "Grammar: if / elif / else and match", ["S-FLOW"],
     ["FR-1: if / elif / else blocks.",
      "FR-2: match with case patterns, typed bindings and a wildcard case."]),
    ("G-LOOPS", "Grammar: for … in, while, break, continue, return", ["S-FLOW"],
     ["FR-1: `for item: Type in collection:` and `while condition:` blocks; break, continue, return."]),
    ("G-COLL", "Grammar: collection literals and access", ["S-TYPES"],
     ["FR-1: List `[a, b]`, map `{key: value}`, set literals as defined in chapter 02; indexing and membership."]),
    ("G-ERR", "Grammar: error declarations, raises and try / except / finally", ["S-ERR"],
     ["FR-1: `error Name(field: Type)`, `raise Name(…)`, `raises A, B` in signatures, try / except Name as binding / finally.",
      "FR-2: require and ensure statements."]),
    ("G-MOD", "Grammar: imports between .isthmos files", ["S-MOD"],
     ["FR-1: Import syntax of chapter 06; Langium scope provider resolves imported symbols across workspace files."]),
    ("G-TEST", "Grammar: test blocks with expect", ["S-TEST"],
     ["FR-1: `test \"description\":` blocks and `expect` statements as defined in chapter 07."]),
]
for key, title, spec_dep, fr in GRAMMAR:
    task(key, "isthmos", "v0.1.0-alpha", "E-GRAMMAR", title, ["type:feature", "area:grammar"],
         size="M", priority="High", blocked_by=["C-INDENT", *spec_dep],
         context="Implements the syntax exactly as written in the referenced specification chapter.",
         fr=fr,
         ac=["AC-1: Every valid example of the referenced chapter parses without diagnostics (parser test per example).",
             "AC-2: Every invalid example of the chapter produces a syntax diagnostic at the right position."],
         interfaces=["packages/language/src/isthmos.langium", "packages/language/test/parsing/*.test.ts"])

epic("E-VALID", "isthmos", "v0.1.0-alpha",
     "Epic: Semantic validation (v0.1)", ["area:validation", "area:types"],
     goal="Reject every ill-typed or ambiguous program before it runs.",
     scope=["Type checking", "Explicit types and identifier rules", "raises checking", "match exhaustiveness"],
     exit_criteria=["All invalid examples of chapters 02–06 are rejected with clear diagnostics"])

VALID = [
    ("V-TYPES", "Type checker: assignability, none-safety and collections",
     ["G-DECL", "G-FUNC", "G-OPS", "G-COLL"],
     ["FR-1: Type of every expression computed; assignment, argument and return compatibility checked per chapter 02.",
      "FR-2: Accessing a T? value without a none check is an error."]),
    ("V-RULES", "Validator: explicit types and descriptive identifiers",
     ["G-DECL", "G-FUNC"],
     ["FR-1: Missing type annotation is an error with a quick fix that inserts the inferred type.",
      "FR-2: Single-letter identifiers are an error (RFC 0002)."]),
    ("V-RAISES", "Validator: raises checking",
     ["G-ERR", "V-TYPES"],
     ["FR-1: Every error that can escape a function is declared in its raises clause or handled; undeclared escapes are errors."]),
    ("V-MATCH", "Validator: match exhaustiveness",
     ["G-FLOW", "V-TYPES"],
     ["FR-1: match over a closed set of cases without a wildcard must cover every case; the diagnostic lists the missing ones."]),
]
for key, title, deps, fr in VALID:
    task(key, "isthmos", "v0.1.0-alpha", "E-VALID", title, ["type:feature", "area:validation"],
         size="M", priority="High", blocked_by=deps,
         context="Semantic rules from the v0.1 specification chapters.",
         fr=fr,
         ac=["AC-1: Validator tests cover each rule with a valid and an invalid case.",
             "AC-2: Diagnostics state the rule, the location and a suggested fix."],
         interfaces=["packages/language/src/validation/*.ts", "packages/language/test/validation/*.test.ts"])

epic("E-EXEC", "isthmos", "v0.1.0-alpha",
     "Epic: Execution and command line (v0.1)", ["area:runtime", "area:cli"],
     goal="Run Isthmos programs and tests from the command line.",
     scope=["TypeScript code generation", "Runtime and minimal standard library", "isthmos check / run / test"],
     exit_criteria=["`isthmos run` executes every example program", "`isthmos test` runs test blocks"])

task("X-CODEGEN", "isthmos", "v0.1.0-alpha", "E-EXEC",
     "Code generation to TypeScript", ["type:feature", "area:runtime"],
     size="L", priority="High", blocked_by=["V-TYPES", "V-RAISES", "G-LOOPS", "G-MOD", "R-RUNTIME"],
     context="RFC 0009: alpha target is TypeScript on Node.js through the `@isthmos/runtime` boundary.",
     fr=["FR-1: Every v0.1 construct is translated to TypeScript; errors map to runtime error classes; require / ensure become runtime checks.",
         "FR-2: Source maps from generated code back to `.isthmos` lines."],
     nfr=["NFR-1: Generated code passes `tsc --strict` without errors."],
     ac=["AC-1: Snapshot tests for each construct.",
         "AC-2: A runtime error points to the original `.isthmos` file and line."],
     interfaces=["packages/codegen-ts/src/*.ts", "packages/runtime/src/*.ts"])

task("X-STDLIB", "isthmos", "v0.1.0-alpha", "E-EXEC",
     "Minimal standard library: text, math, dates, console", ["type:feature", "area:stdlib"],
     size="M", priority="Medium", blocked_by=["X-CODEGEN"],
     context="Enough standard functionality to write real programs in v0.1.",
     fr=["FR-1: Typed declarations in `.isthmos` files with TypeScript implementations in the runtime for: text (length, split, join, trim, contains, upper, lower, format), math (round, floor, ceil, min, max, abs), dates (today, now, parse, add, difference), console (print)."],
     ac=["AC-1: Every stdlib function has a test written in Isthmos."],
     interfaces=["packages/runtime/stdlib/*.isthmos", "packages/runtime/src/stdlib/*.ts"])

task("X-CLI", "isthmos", "v0.1.0-alpha", "E-EXEC",
     "CLI: isthmos check, run and test", ["type:feature", "area:cli"],
     size="M", priority="High", blocked_by=["X-CODEGEN", "G-TEST"],
     context="The command line is the primary interface for humans, agents and CI.",
     fr=["FR-1: `isthmos check <path>` validates and exits non-zero on errors.",
         "FR-2: `isthmos run <file>` compiles and executes.",
         "FR-3: `isthmos test [path]` discovers and runs test blocks and reports results."],
     nfr=["NFR-1: `--format json` output for every command so agents can parse results."],
     ac=["AC-1: End-to-end tests for the three commands, including exit codes and JSON output."],
     interfaces=["packages/cli/src/*.ts"])

task("X-EXAMPLES", "isthmos", "v0.1.0-alpha", "E-EXEC",
     "Example programs for v0.1", ["type:docs", "area:runtime", "good first issue"],
     size="S", priority="Medium", blocked_by=["X-CLI", "X-STDLIB"],
     context="Examples are the acceptance test of the whole milestone.",
     fr=["FR-1: examples/ with at least: body mass index calculator with errors, appointment slot scheduler using collections and loops, simple vital-signs alert rules with match."],
     ac=["AC-1: CI runs `isthmos test examples/` and `isthmos run` on every example."],
     interfaces=["examples/*.isthmos"])

epic("E-EDITOR", "isthmos", "v0.1.0-alpha",
     "Epic: Editor support (v0.1)", ["area:lsp"],
     goal="Comfortable editing of .isthmos files in VS Code.",
     scope=["Language server", "VS Code extension"],
     exit_criteria=["Extension installable from a .vsix with highlighting and diagnostics"])

task("L-VSCODE", "isthmos", "v0.1.0-alpha", "E-EDITOR",
     "VS Code extension: highlighting, diagnostics, navigation", ["type:feature", "area:lsp"],
     size="M", priority="Medium", blocked_by=["V-TYPES", "G-MOD"],
     context="Langium provides the language server; the extension packages it.",
     fr=["FR-1: TextMate grammar for highlighting; diagnostics from validators; go to definition across modules; hover shows the declared type.",
         "FR-2: File association for `.isthmos`."],
     ac=["AC-1: `pnpm --filter vscode-extension package` produces a .vsix that installs and works on the examples."],
     interfaces=["packages/vscode-extension/*", "packages/lsp/*"])

# ===================================================== v0.2.0-alpha

epic("E-SPEC02", "spec", "v0.2.0-alpha",
     "Epic: Classes and concurrency specification", ["type:spec"],
     goal="Normative chapters for classes and async / parallel execution.",
     scope=["Chapter 08 classes", "Chapter 09 concurrency"],
     exit_criteria=["Both chapters merged with valid and invalid examples"])

task("S-CLASS", "spec", "v0.2.0-alpha", "E-SPEC02",
     "Chapter 08: classes and modifiers", ["type:spec", "area:types"],
     size="M", priority="High", blocked_by=["S-FUNC"],
     context="Accepted RFC 0004: `method` inside classes, no dunder methods.",
     fr=["FR-1: class, `constructor(private readonly name: T)` parameter properties, this, method, extends (single inheritance), implements.",
         "FR-2: Modifiers public (default), private, protected, abstract, override (mandatory when overriding), static, readonly."],
     ac=["AC-1: Every rule has a valid and an invalid fully typed example."])

task("S-ASYNC", "spec", "v0.2.0-alpha", "E-SPEC02",
     "Chapter 09: async, Task[T] and structured parallelism", ["type:spec", "area:concurrency"],
     size="M", priority="High", blocked_by=["S-FUNC", "S-ERR"],
     context="Async functions return Task[T]; there are no user-facing promises. Parallel work is structured: tasks started in a block finish or are cancelled before the block ends.",
     fr=["FR-1: `async function` returns Task[T]; `await` only inside async functions; errors propagate through raises.",
         "FR-2: A structured parallelism block whose keyword and semantics (cancellation on first error, result collection) are decided through an RFC drafted in this task."],
     ac=["AC-1: Chapter merged and the parallelism RFC is in Discussion or Accepted."])

epic("E-V02", "isthmos", "v0.2.0-alpha",
     "Epic: Classes and concurrency implementation", ["area:grammar", "area:concurrency"],
     goal="Implement chapters 08 and 09 end to end (grammar, validation, code generation).",
     scope=["Classes", "async / await", "Structured parallelism"],
     exit_criteria=["Examples using classes and parallel FHIR-like calls run with `isthmos run`"])

task("I-CLASS", "isthmos", "v0.2.0-alpha", "E-V02",
     "Classes: grammar, validation and code generation", ["type:feature", "area:grammar", "area:types"],
     size="L", priority="High", blocked_by=["S-CLASS", "X-CODEGEN"],
     context="Implements chapter 08.",
     fr=["FR-1: Grammar, type rules (inheritance, override, abstract, visibility) and TypeScript generation for classes."],
     ac=["AC-1: All chapter 08 examples behave as specified (parser, validator and run tests)."])

task("I-ASYNC", "isthmos", "v0.2.0-alpha", "E-V02",
     "async / await with Task[T]", ["type:feature", "area:concurrency"],
     size="M", priority="High", blocked_by=["S-ASYNC", "X-CODEGEN"],
     context="Implements chapter 09, async part.",
     fr=["FR-1: Grammar, validation (await outside async is an error, Task[T] typing) and generation to TypeScript async functions."],
     ac=["AC-1: All async examples of chapter 09 pass."])

task("I-PARALLEL", "isthmos", "v0.2.0-alpha", "E-V02",
     "Structured parallelism block", ["type:feature", "area:concurrency"],
     size="M", priority="Medium", blocked_by=["I-ASYNC"],
     context="Implements the accepted parallelism RFC from chapter 09.",
     fr=["FR-1: Tasks started inside the block run concurrently; the first error cancels the others and propagates; results are typed."],
     ac=["AC-1: Tests prove cancellation on error and ordered, typed results."])

# ===================================================== v0.3.0-alpha

epic("E-SPEC03", "spec", "v0.3.0-alpha",
     "Epic: Health capabilities specification", ["type:spec", "area:fhir"],
     goal="Normative chapters for the health-specific parts of the language.",
     scope=["Standard namespaces", "Audit, provenance and consent", "Packages", "Authorization", "Data access"],
     exit_criteria=["Chapters 10–14 merged"], priority="Medium")

SPEC03 = [
    ("S-NS", "Chapter 10: built-in standard namespaces", ["area:fhir", "area:terminology"],
     ["FR-1: fhir (R5 first, version inferred from installed IGs, R6 as ballot), snomed, loinc, icd, ucum, atc, whodrug, meddra, openehr, openhie, ihe, smart, db: what each provides and how its server is configured.",
      "FR-2: Code[ValueSet] semantics, Quantity[dimension] with UCUM, Id[T] / Ref[T], PHI[T]."]),
    ("S-AUDIT", "Chapter 11: audit, provenance and consent", ["area:security"],
     ["FR-1: AuditEvent (IHE BALP) and Provenance generated by default in development and production, adjusted by installed IG profiles.",
      "FR-2: Consent enforced only in production, only for patient data, requires a Consent profile; error ConsentDenied."]),
    ("S-PKG", "Chapter 12: packages and supply-chain security", ["area:packages", "area:security"],
     ["FR-1: isthmos install / uninstall, isthmos-packages.json and lock file, IG precedence institutional > national > international > base, isthmos.toml for runtime configuration.",
      "FR-2: No install scripts, content-addressed store, minimum version selection, 7-day quarantine, provenance signatures, SBOM, capability declarations."]),
    ("S-AUTH", "Chapter 13: authorization and scopes", ["area:security"],
     ["FR-1: Declarative authorization block applied to Keycloak (isthmos auth plan / apply / check).",
      "FR-2: SMART v2 scopes and IHE transaction scopes as typed values (smart.patient(…), ihe.scope(ITI_78)); requires and token.permits."]),
    ("S-DATA", "Chapter 14: data access (db, SQL on FHIR, AQL)", ["area:fhir"],
     ["FR-1: db for legacy databases, read-only by default; dataset compiled to SQL on FHIR ViewDefinition; typed AQL queries."]),
]
for key, title, areas, fr in SPEC03:
    task(key, "spec", "v0.3.0-alpha", "E-SPEC03", title, ["type:spec", *areas],
         size="M", priority="Medium", blocked_by=["S-TYPES"],
         context="Health-specific chapter. Design decisions not yet covered by an accepted RFC must be drafted as RFCs within this task.",
         fr=fr,
         ac=["AC-1: Every rule has a fully typed example.",
             "AC-2: New design decisions are filed as RFCs and linked."])

epic("E-FHIR", "isthmos", "v0.3.0-alpha",
     "Epic: FHIR R5 capabilities", ["area:fhir"],
     goal="Write programs that read, validate and write FHIR R5 data, running unchanged on three servers.",
     scope=["R5 type generation", "FHIR client runtime", "Code[ValueSet]", "Local servers", "End-to-end example and interoperability tests"],
     exit_criteria=["The end-to-end example passes against HAPI FHIR, Firely Server and Microsoft FHIR Server"])

task("H-TYPES", "isthmos", "v0.3.0-alpha", "E-FHIR",
     "fhir namespace: generate R5 types from StructureDefinitions", ["type:feature", "area:fhir", "area:types"],
     size="L", priority="High", blocked_by=["S-NS", "I-CLASS"],
     context="Types come from the official package hl7.fhir.r5.core; the generator must be version-agnostic so R4 and R6 can follow.",
     fr=["FR-1: Generator reads StructureDefinitions from an NPM FHIR package and emits Isthmos type declarations for resources, datatypes and primitive types, with cardinality mapped to T?, list[T], nonempty[T].",
         "FR-2: Choice types ([x]) and references (Ref[T]) are typed."],
     ac=["AC-1: Generated declarations for all R5 resources compile.",
         "AC-2: Snapshot tests for Patient, Observation and ImagingStudy."],
     interfaces=["packages/fhir-codegen/*", "packages/runtime/fhir/r5/*"])

task("H-CLIENT", "isthmos", "v0.3.0-alpha", "E-FHIR",
     "FHIR R5 client runtime: read, search, create, update, transaction", ["type:feature", "area:fhir"],
     size="L", priority="High", blocked_by=["H-TYPES", "I-ASYNC"],
     context="Async, typed FHIR REST operations behind the fhir namespace.",
     fr=["FR-1: Operations read, search (typed parameters), create, update, transaction; OperationOutcome mapped to typed errors.",
         "FR-2: Server base URL from isthmos.toml."],
     nfr=["NFR-1: No PHI in logs by default."],
     ac=["AC-1: Contract tests against a mock server cover every operation and error mapping."])

task("H-VALUESET", "isthmos", "v0.3.0-alpha", "E-FHIR",
     "Code[ValueSet] bindings backed by a terminology server", ["type:feature", "area:terminology", "area:types"],
     size="M", priority="Medium", blocked_by=["H-TYPES"],
     context="Bindings are checked at build time when the ValueSet is closed.",
     fr=["FR-1: Expand ValueSets at build time ($expand), cache expansions, check exhaustive match over codes."],
     ac=["AC-1: A match missing a code of a closed ValueSet is a compile error listing the missing codes."])

task("H-SERVICES", "isthmos", "v0.3.0-alpha", "E-FHIR",
     "isthmos services: local FHIR R5 servers (HAPI, Firely, Microsoft)", ["type:feature", "area:cli", "area:fhir"],
     size="M", priority="High", blocked_by=["X-CLI"],
     context="Developers and agents need disposable FHIR servers to test against.",
     fr=["FR-1: `isthmos services up fhir-server --engine hapi|firely|microsoft` starts the server in Docker configured for R5; `down` and `status` commands.",
         "FR-2: HAPI FHIR (hapiproject/hapi) is the default.",
         "FR-3: Firely Server (firely/server) requires the user's own license file path; the license is never bundled or committed.",
         "FR-4: Microsoft FHIR Server (mcr.microsoft.com/healthcareapis, R5 image) with its SQL Server container."],
     ac=["AC-1: Each engine answers GET /metadata with fhirVersion 5.0.0."])

task("H-E2E", "isthmos", "v0.3.0-alpha", "E-FHIR",
     "End-to-end example: read and validate a Patient on three FHIR servers", ["type:feature", "area:fhir"],
     size="M", priority="High", blocked_by=["H-CLIENT", "H-SERVICES"],
     context="First demonstrable health slice of Isthmos.",
     fr=["FR-1: examples/patient-read.isthmos creates a synthetic Patient, reads it back, checks its type and prints typed fields.",
         "FR-2: The same program runs unchanged against the three engines."],
     ac=["AC-1: CI job runs the example against HAPI; a documented manual run covers Firely and Microsoft."])

task("H-INTEROP", "isthmos", "v0.3.0-alpha", "E-FHIR",
     "Interoperability test suite across FHIR servers", ["type:chore", "area:fhir", "area:ci"],
     size="M", priority="Medium", blocked_by=["H-E2E"],
     context="Servers differ in search, transactions and error responses; the language must hide or document those differences.",
     fr=["FR-1: Test suite for read, search, create, update and transaction executed against each engine.",
         "FR-2: docs/fhir-server-differences.md records every behavioral difference found."],
     ac=["AC-1: Suite runs per engine and reports results in JSON."])

# ------------------------------------------------------------ rendering

def ref(item):
    return f"{ORG}/{item['repo']}#{item['number']}"


def bullets(lines):
    return "\n".join(f"- {line}" for line in lines) if lines else "- None"


def render(item, index):
    parent = index.get(item["parent"]) if item.get("parent") else None
    blockers = [index[key] for key in item["blocked_by"]]
    lines = [f"<!-- isthmos-key: {item['key']} -->"]
    if item["kind"] == "epic":
        lines += ["## Goal", item["goal"], "",
                  "## Scope", bullets(item["scope"]), "",
                  "## Exit criteria", bullets(item["exit_criteria"]), "",
                  "## Tasks", "Tracked as sub-issues of this epic."]
        return "\n".join(lines)
    nfr = REPO_NFR.get(item["repo"], []) + item["nfr"]
    dod = COMMON_DOD + REPO_DOD.get(item["repo"], [])
    lines += ["## Context", item["context"]]
    if parent:
        lines += ["", f"Parent epic: {ref(parent)}"]
    lines += ["", "## Functional requirements", bullets(item["fr"]),
              "", "## Non-functional requirements", bullets(nfr),
              "", "## Acceptance criteria", "\n".join(f"- [ ] {a}" for a in item["ac"]),
              "", "## Scope",
              "**In:** " + ("; ".join(item["scope_in"]) if item["scope_in"] else "Exactly the requirements above."),
              "",
              "**Out:** " + ("; ".join(item["scope_out"]) if item["scope_out"] else "Anything not listed above."),
              "", "## Interfaces", bullets(item["interfaces"]) if item["interfaces"] else "- To be determined by the implementer within the scope; list them in the PR.",
              "", "## Dependencies", bullets([f"Blocked by {ref(b)} — {b['title']}" for b in blockers]),
              "", "## Verification", "```bash", item["verify"] or VERIFY[item["repo"]], "```",
              "", "## Definition of done", "\n".join(f"- [ ] {d}" for d in dod),
              "", "## Execution", f"Executor: **{item['executor']}** · Size: **{item['size']}** · Priority: **{item['priority']}**"]
    return "\n".join(lines)

# ---------------------------------------------------------------- steps

def setup_labels():
    print("==> Labels")
    for repo in REPOS:
        for name, color, desc in LABELS:
            gh("label", "create", name, "-R", f"{ORG}/{repo}", "--color", color,
               "--description", desc, "--force")
        print(f"    {repo} ok")


def setup_milestones():
    print("==> Milestones")
    for repo in REPOS:
        existing = gh("api", f"repos/{ORG}/{repo}/milestones?state=all&per_page=100",
                      "--jq", ".[].title").splitlines()
        for title, desc in MILESTONES:
            if title not in existing:
                gh("api", f"repos/{ORG}/{repo}/milestones", "-f", f"title={title}",
                   "-f", f"description={desc}")
        print(f"    {repo} ok")


def setup_issue_types():
    print("==> Issue types")
    existing = {t["name"] for t in gh_json("api", f"orgs/{ORG}/issue-types")}
    for name, (desc, color) in ISSUE_TYPES.items():
        if name not in existing:
            gh("api", "-X", "POST", f"orgs/{ORG}/issue-types", "-f", f"name={name}",
               "-f", f"description={desc}", "-f", f"color={color}", "-F", "is_enabled=true")
    print("    ok")


def set_issue_types():
    print("==> Issue type per issue")
    for item in ITEMS:
        wanted = "Epic" if item["kind"] == "epic" else "Task"
        gh("api", "-X", "PATCH", f"repos/{ORG}/{item['repo']}/issues/{item['number']}",
           "-f", f"type={wanted}", "--silent")
    print("    ok")


def setup_project():
    print("==> Project")
    projects = gh_json("project", "list", "--owner", ORG, "--format", "json")["projects"]
    match = [p for p in projects if p["title"] == PROJECT]
    if not match:
        sys.exit(f'Project "{PROJECT}" not found in {ORG}. Create it first.')
    number, project_id = match[0]["number"], match[0]["id"]
    fields = gh_json("project", "field-list", str(number), "--owner", ORG, "--format", "json",
                     "--limit", "100")["fields"]
    names = {f["name"] for f in fields}
    for name, options in PROJECT_FIELDS.items():
        if name not in names:
            gh("project", "field-create", str(number), "--owner", ORG, "--name", name,
               "--data-type", "SINGLE_SELECT", "--single-select-options", ",".join(options))
    fields = gh_json("project", "field-list", str(number), "--owner", ORG, "--format", "json",
                     "--limit", "100")["fields"]
    field_map = {f["name"]: f for f in fields}
    print(f"    {PROJECT} = #{number}")
    return number, project_id, field_map


def existing_issues():
    found = {}
    for repo in REPOS:
        issues = gh_json("issue", "list", "-R", f"{ORG}/{repo}", "--state", "all",
                         "--limit", "500", "--json", "number,body,id")
        for issue in issues:
            body = issue.get("body") or ""
            if "<!-- isthmos-key: " in body:
                key = body.split("<!-- isthmos-key: ", 1)[1].split(" -->", 1)[0]
                found[key] = (repo, issue["number"])
    return found


def create_issues():
    print("==> Issues")
    index = {item["key"]: item for item in ITEMS}
    existing = existing_issues()
    for item in ITEMS:                       # ITEMS is ordered: blockers before dependents
        if item["key"] in existing:
            item["number"] = existing[item["key"]][1]
            item["new"] = False
            print(f"    skip  [{item['repo']}] {item['title']}")
            continue
        url = gh("issue", "create", "-R", f"{ORG}/{item['repo']}", "--title", item["title"],
                 "--body", render(item, index), "--label", ",".join(item["labels"]),
                 "--milestone", item["milestone"])
        item["number"] = int(url.rstrip("/").rsplit("/", 1)[1])
        item["url"] = url
        item["new"] = True
        print(f"    new   [{item['repo']}] #{item['number']} {item['title']}")
    for item in ITEMS:
        item.setdefault("url", f"https://github.com/{ORG}/{item['repo']}/issues/{item['number']}")
        item["db_id"] = int(gh("api", f"repos/{ORG}/{item['repo']}/issues/{item['number']}",
                               "--jq", ".id"))
    return index


def link_relations(index):
    print("==> Sub-issues and dependencies")
    for item in ITEMS:
        if not item.get("new"):
            continue
        if item.get("parent"):
            parent = index[item["parent"]]
            result = subprocess.run(
                ["gh", "api", "-X", "POST",
                 f"repos/{ORG}/{parent['repo']}/issues/{parent['number']}/sub_issues",
                 "-F", f"sub_issue_id={item['db_id']}"], capture_output=True, text=True)
            if result.returncode != 0:
                warn(f"sub-issue link failed for #{item['number']} ({result.stderr.strip()[:120]})")
        for key in item["blocked_by"]:
            blocker = index[key]
            result = subprocess.run(
                ["gh", "api", "-X", "POST",
                 f"repos/{ORG}/{item['repo']}/issues/{item['number']}/dependencies/blocked_by",
                 "-F", f"issue_id={blocker['db_id']}"], capture_output=True, text=True)
            if result.returncode != 0:
                warn(f"blocked-by link failed for #{item['number']} <- {key} "
                     "(the dependency is still written in the issue body)")
    print("    ok")


def add_to_project(number, project_id, field_map):
    print("==> Project items and fields")

    def option_id(field_name, option_name):
        field = field_map.get(field_name)
        if not field:
            return None, None
        for option in field.get("options", []):
            if option["name"].lower() == option_name.lower():
                return field["id"], option["id"]
        return field["id"], None

    for item in ITEMS:
        if not item.get("new"):
            continue
        added = gh_json("project", "item-add", str(number), "--owner", ORG,
                        "--url", item["url"], "--format", "json")
        values = {
            "Executor": item["executor"],
            "Size": item["size"],
            "Priority": item["priority"],
            "Status": "Backlog",
        }
        for field_name, option_name in values.items():
            if not option_name:
                continue
            field_id, opt_id = option_id(field_name, option_name)
            if field_id and opt_id:
                gh("project", "item-edit", "--id", added["id"], "--project-id", project_id,
                   "--field-id", field_id, "--single-select-option-id", opt_id)
    print("    ok")


def main():
    setup_labels()
    setup_milestones()
    setup_issue_types()
    number, project_id, field_map = setup_project()
    index = create_issues()
    set_issue_types()
    link_relations(index)
    add_to_project(number, project_id, field_map)
    epics = sum(1 for i in ITEMS if i["kind"] == "epic")
    print(f"==> Done: {epics} epics, {len(ITEMS) - epics} tasks")


if __name__ == "__main__":
    main()
