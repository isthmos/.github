# Decision: FHIR version support (2026-12-11)

Not authoritative: the issues and accepted RFCs win on any difference (AGENTS.md §1).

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
