# Decision: design vision review (2026-12-11)

Not authoritative: the issues and accepted RFCs win on any difference (AGENTS.md §1).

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
