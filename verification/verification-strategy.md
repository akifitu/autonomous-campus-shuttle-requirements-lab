# Verification Strategy — Autonomous Campus Shuttle System

## 1. Purpose

This document defines the philosophy, levels, and methods used to verify that the ACSS satisfies its requirements baseline. It establishes the hierarchy of verification activities and the criteria for achieving "verified" status for each requirement.

---

## 2. Verification Hierarchy

Verification occurs at four levels, corresponding to the programme's decomposition hierarchy:

```
Level 1: Subsystem Component Test
    └── Tests individual hardware or software components in isolation.
        Example: Testing the LiDAR obstacle detection range on a test bench.

Level 2: Subsystem Integration Test
    └── Tests integrated subsystem behaviour against subsystem requirements.
        Example: Testing the SAF subsystem's safe-state transition latency.

Level 3: System Integration Test
    └── Tests complete vehicle behaviour against system requirements in a
        controlled off-road environment.
        Example: Testing stopping distance at maximum speed on a private track.

Level 4: Operational Acceptance Test
    └── Tests system performance on the live campus route under representative
        conditions. Conducted after all Level 3 tests are passed.
        Example: 30-day schedule adherence measurement on the North-Central route.
```

---

## 3. Verification Methods

| Code | Method | Description | Appropriate When |
|---|---|---|---|
| **T** | Test | The system is exercised under controlled conditions and the result is measured against a quantitative pass/fail criterion. | Performance thresholds, timing requirements, sensor specifications, safety triggers. |
| **A** | Analysis | Calculations, simulations, or models are used to predict system behaviour and compare against the requirement threshold. | Requirements that cannot be tested in the physical environment (e.g., long-term availability), or where direct test would be hazardous. |
| **I** | Inspection | The system or artefact is examined visually, dimensionally, or by reviewing documentation to confirm compliance. | Structural or interface requirements, documentation requirements, data format requirements. |
| **D** | Demonstration | The system is operated to show that a function works, without precise measurement. | Binary capability requirements where pass/fail is unambiguous without measurement instruments. |

---

## 4. Verification Status Codes

| Status | Meaning |
|---|---|
| **Planned** | Verification activity defined but not yet executed. |
| **In Progress** | Verification activity is being executed. |
| **Passed** | Objective evidence demonstrates requirement is satisfied. |
| **Failed** | Evidence demonstrates the requirement is not satisfied. An NCR (Non-Conformance Report) must be raised. |
| **Waived** | Requirement is accepted without verification by a formally approved waiver. Waivers must be signed by the Safety Office for any SAFETY-priority requirement. |
| **In Review** | Requirement has been changed and previously passing evidence must be re-evaluated. |

---

## 5. Safety-Priority Requirements

All requirements with `PRIORITY: SAFETY` must reach status `Passed` before the ACSS is authorised for revenue passenger service. The University Safety Office holds the authorisation gate. No safety requirement may be `Waived` without the explicit written approval of the Safety Office Director and the University Legal Counsel.

Current SAFETY-priority requirements:

| UID | Title |
|---|---|
| SYS-001 | Maximum Operational Speed |
| SYS-003 | Maximum Stopping Distance |
| SYS-006 | Passenger-Accessible Emergency Stop |
| SYS-007 | Forward Obstacle Detection Range |
| SYS-008 | Pedestrian Right-of-Way Response |
| SYS-010 | Automatic Safe-State Entry |
| SYS-022 | Automated Incident Logging |
| SYS-023 | Communication Redundancy |
| NAV-002 | Dynamic Obstacle Avoidance Path Planning |
| NAV-003 | Dual-Profile Speed Governor |
| SAF-001 | Emergency Stop Actuator Response Time |
| SAF-002 | LiDAR-Based Obstacle Classification |
| SAF-003 | Autonomous Safe-State Transition on Fault |
| SAF-004 | Control System Watchdog Timer |
| FLT-001 | Primary and Secondary Telematics Link |

---

## 6. Verification Evidence Requirements

For each completed verification activity, the following evidence package must be archived in the programme document management system:

| Evidence Element | Required For |
|---|---|
| Test procedure document (version-controlled) | All T and D |
| Raw test data (instrument output, log files) | All T |
| Test report with pass/fail conclusion | All T, D, A |
| Analysis report with calculation workbook | All A |
| Inspector name, date, and signature | All I |
| Photographs or video (where applicable) | SAFETY-priority T and D |
| Non-conformance report (if failed) | Any Failed result |

---

## 7. Regression Strategy

Any change to a baselined requirement that affects a previously `Passed` verification result triggers a regression assessment. The SE Lead must:

1. Set affected requirements to status `In Review` in the verification matrix.
2. Determine whether existing test evidence still supports the changed requirement.
3. Either re-run the verification activity or document a written argument that existing evidence remains valid.
4. Update the verification matrix to `Passed` or `Failed` accordingly.

This process is illustrated in the RFC-001 impact analysis in `docs/change-management.md`.

---

## 8. Independent Verification Principle

No engineer may sign off the verification of a requirement that they personally authored or for which they were the primary implementer. The independence rule is:

- **SAFETY-priority requirements:** Verification must be witnessed by at least one independent engineer not involved in the subsystem implementation.
- **MANDATORY requirements:** Verification may be performed by the implementing team but must be reviewed by the SE Lead.
- **DESIRABLE requirements:** No independence constraint beyond normal peer review.
