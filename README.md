# Autonomous Campus Shuttle Requirements Lab

<!-- Badges placeholder -->
![Status](https://img.shields.io/badge/status-active-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)
![Requirements](https://img.shields.io/badge/requirements-StrictDoc--style-orange)
![CI](https://img.shields.io/badge/CI-GitHub%20Actions-blue)

A portfolio-quality systems engineering repository demonstrating the **full requirements engineering lifecycle** for a fictional **Autonomous Campus Shuttle System (ACSS)** deployed at Greenfield University. Every artefact — from raw stakeholder needs through subsystem allocation, verification planning, hazard analysis, and traceability — is authored, linked, and maintained as if this were a real programme.

---

## Why This Project Matters in Systems Engineering

Requirements are the contractual spine of any engineered system. Poor requirements — ambiguous "shall" statements, broken traceability, unverified allocations — are consistently identified as the leading root cause of project overruns and system failures in both defence and commercial programmes. This repository illustrates how a disciplined approach to requirements engineering:

- Converts fuzzy stakeholder wishes into verifiable, unambiguous, atomic statements.
- Maintains bidirectional traceability so that any change propagates visibly through the architecture.
- Connects every requirement to a concrete verification method before design begins, preventing late-stage test surprises.
- Supports change impact analysis so programme managers can reason about cost and risk before approving a change.

The ACSS scenario is intentionally modest in physical scale but representative of the multi-stakeholder, safety-critical complexity found in autonomous vehicle, smart-campus, and transit programmes.

---

## Repository Architecture

```
autonomous-campus-shuttle-requirements-lab/
│
├── README.md                          ← You are here
├── LICENSE
├── .gitignore
│
├── docs/                              ← Programme context and engineering guidance
│   ├── project-purpose.md             ← Mission, scope, and operational concept
│   ├── stakeholder-analysis.md        ← Identified stakeholders and their concerns
│   ├── glossary.md                    ← Controlled vocabulary
│   ├── requirements-writing-guidelines.md  ← Rules + 8 bad-vs-good examples
│   └── change-management.md          ← Change process + worked impact analysis
│
├── requirements/                      ← StrictDoc-style requirement artefacts
│   ├── stakeholder-needs.sdoc         ← 12 stakeholder needs (SNE-XXX)
│   ├── system-requirements.sdoc       ← 24 system requirements (SYS-XXX)
│   └── subsystem-requirements.sdoc    ← 16 subsystem requirements across 4 subsystems
│
├── verification/                      ← How requirements will be proven
│   ├── verification-strategy.md       ← Philosophy, levels, and approach
│   ├── verification-matrix.csv        ← Req ID → method → status → test case
│   └── test-cases.md                  ← 15 detailed test cases (TC-XXX)
│
├── risks/                             ← Safety and programme risk
│   ├── hazard-log.md                  ← Operational hazards linked to requirements
│   └── risk-register.md              ← Programme risks with mitigations
│
├── tools/                             ← Lightweight automation
│   ├── build_traceability_report.py   ← Parses .sdoc files; produces coverage report
│   └── README.md                      ← Tool usage and dependency notes
│
├── examples/                          ← Pre-generated artefacts for quick review
│   └── generated-traceability-report.md
│
└── .github/workflows/
    └── verify.yml                     ← CI: runs traceability script on every push
```

---

## Competencies Demonstrated

| Competency | Evidence in this Repository |
|---|---|
| Stakeholder elicitation | `docs/stakeholder-analysis.md`, `requirements/stakeholder-needs.sdoc` |
| Requirements decomposition | SNE → SYS → Subsystem hierarchy in `.sdoc` files |
| Verification planning | `verification/verification-strategy.md`, matrix, test cases |
| Traceability management | PARENT links in all requirements; Python tool checks coverage |
| Change impact analysis | `docs/change-management.md` worked example |
| Hazard-driven requirements | `risks/hazard-log.md` with requirement cross-references |
| Requirements quality | `docs/requirements-writing-guidelines.md` with 8 anti-patterns |
| Tooling and automation | Python script + GitHub Actions CI pipeline |

---

## How to Run the Traceability Script

**Prerequisites:** Python 3.8+ (standard library only — no pip install required).

```bash
# From the repository root
python tools/build_traceability_report.py

# To write the report to a file
python tools/build_traceability_report.py --output examples/generated-traceability-report.md
```

The script will:
1. Parse all `.sdoc` files under `requirements/`.
2. Count requirements by type and status.
3. Check for missing PARENT links where expected.
4. Produce a coverage summary showing which SYS requirements have subsystem allocations and test coverage.
5. Print a structured Markdown report to stdout (or file).

Expected runtime: < 1 second.

---

## Limitations

- The `.sdoc` files follow a simplified StrictDoc-compatible grammar. The full StrictDoc toolchain is **not** required to read or process them; the included Python script is self-contained.
- Verification status columns in the matrix are set to "Planned" — no physical hardware or simulation exists.
- Numerical values (speeds, distances, latencies) are representative of a low-speed campus vehicle and should be re-derived for any real programme.
- The scenario is entirely fictional; Greenfield University, its campuses, and the ACSS programme do not exist.

---

## Future Work

- Integrate the real [StrictDoc](https://github.com/strictdoc-project/strictdoc) toolchain for HTML/PDF export.
- Add a Model-Based Systems Engineering (MBSE) layer using SysML block and activity diagrams.
- Expand the hazard log to a full HARA (Hazard Analysis and Risk Assessment) following ISO 26262 / UL 4600 structure.
- Implement a GitHub Actions workflow that fails the build when any SYS requirement lacks a linked test case.
- Add a `decisions/` directory with Architecture Decision Records (ADRs).

---

## Quick-Start Reading Order

For a reviewer unfamiliar with systems engineering, the recommended reading order is:

1. `docs/project-purpose.md` — understand what the system does
2. `docs/stakeholder-analysis.md` — understand who cares and why
3. `requirements/stakeholder-needs.sdoc` → `system-requirements.sdoc` → `subsystem-requirements.sdoc` — follow the decomposition chain
4. `verification/verification-matrix.csv` — see how requirements map to tests
5. `docs/change-management.md` — see what happens when a requirement changes
6. `tools/build_traceability_report.py` — run the report and inspect the output

---

## Author

Prepared as a portfolio artefact demonstrating systems engineering competencies.
Intended audience: graduate programme admissions committees, internship programme managers, and hiring engineers at organisations practising model-based or document-based systems engineering.

---

*All scenario content is fictional and safe for public use. No proprietary or sensitive information is included.*
