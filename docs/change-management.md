# Change Management — ACSS Requirements

## 1. Purpose

This document defines the process for proposing, assessing, approving, and implementing changes to the ACSS requirements baseline. It also provides a worked example of a change impact analysis to illustrate how one changed requirement propagates downstream.

---

## 2. Change Process Overview

```
Requestor submits RFC
        │
        ▼
Change Control Board (CCB) triages RFC
        │
        ├─── Rejected ──► Requestor notified; RFC closed
        │
        ▼
Impact Analysis performed by SE Lead
        │
        ▼
CCB reviews impact; votes to Approve / Defer / Reject
        │
        ├─── Approved ──► SE Lead edits requirement; updates traceability matrix;
        │                 re-runs traceability script; updates affected test cases;
        │                 notifies downstream teams
        │
        └─── Deferred ──► RFC placed in backlog; reviewed at next programme review
```

---

## 3. Request for Change (RFC) Template

| Field | Description |
|---|---|
| RFC-ID | Sequential identifier: RFC-{NNN} |
| Date | Date submitted |
| Requestor | Name and role |
| Requirement(s) affected | UIDs |
| Nature of change | New / Modify / Delete |
| Description | Precise description of the proposed change |
| Justification | Why the change is needed (safety finding, new stakeholder need, regulatory update, error correction) |
| Urgency | Routine / Urgent / Safety-Critical |
| Impact estimate | Initial estimate of affected documents, requirements, test cases |

---

## 4. Impact Analysis Criteria

When a requirement is changed, the SE Lead must assess all of the following:

| Domain | Questions to Answer |
|---|---|
| **Traceability** | Which child requirements derive from the changed requirement? Which test cases reference it? |
| **Verification** | Do existing test cases still cover the changed requirement? Do acceptance criteria need updating? |
| **Design** | Which subsystems are allocated the changed requirement? Do their interface specifications need revision? |
| **Safety** | Does the change affect any hazard mitigation? Does the Hazard Log need updating? |
| **Cost/Schedule** | Does the change require additional test infrastructure, software development, or hardware modification? |
| **Programme** | Does the change affect the Safety Case submission date? |

---

## 5. Worked Change Impact Analysis

### RFC-001 — Increase Maximum Operational Speed

**Date:** 2025-09-14
**Requestor:** Campus Operations (STK-03)
**Nature:** Modify
**Urgency:** Routine

#### 5.1 Proposed Change

| | Before | After |
|---|---|---|
| **Requirement** | SYS-001 | SYS-001 (revised) |
| **Statement** | The ACSS shall not exceed a maximum operational speed of 25 km/h on any campus road corridor. | The ACSS shall not exceed a maximum operational speed of 30 km/h on designated express corridor segments, as defined in the ACSS Route Configuration File, and shall not exceed 25 km/h on all other campus road corridors. |

**Justification:** The North-to-Central express corridor is 1.8 km of straight, low-pedestrian-density road. Campus Operations requests a 30 km/h limit on this segment to reduce peak-hour headway from 10 minutes to 8 minutes without adding a vehicle to the fleet.

---

#### 5.2 Directly Affected Requirements

| UID | Title | Change Required |
|---|---|---|
| SYS-001 | Maximum Operational Speed | Modified (see above) |
| SYS-003 | Maximum Stopping Distance | Must be re-derived: at 30 km/h, kinetic energy increases by 44% vs. 25 km/h. Stopping distance threshold of 5 m may no longer be achievable. Requires re-analysis. |
| SYS-007 | Obstacle Detection Range | At 30 km/h, reaction time budget is reduced. The 30 m detection range may need to increase to maintain equivalent time-to-stop margin. Requires analysis. |
| NAV-003 | Speed Governor Enforcement | Must enforce two speed profiles (30 km/h and 25 km/h) based on route segment. Requires software update. |

---

#### 5.3 Indirectly Affected Artefacts

| Artefact | Impact |
|---|---|
| `verification/test-cases.md` → TC-002 | Speed limit verification test must be updated to test both 25 km/h and 30 km/h profiles on respective segments. |
| `verification/test-cases.md` → TC-003 | Stopping distance test must be re-run at 30 km/h. Pass/fail threshold may need revision pending analysis output. |
| `verification/verification-matrix.csv` | Rows for SYS-001, SYS-003, SYS-007 must be updated to status "In Review" pending re-verification. |
| `risks/hazard-log.md` → HAZ-002 | Speed-related pedestrian collision hazard. Risk severity reassessment required at 30 km/h. |
| `risks/risk-register.md` → RSK-001 | Programme risk updated to reflect additional test campaign cost. |
| Route Configuration File (not in this repo) | Express corridor segment boundaries must be defined and configuration-managed. |

---

#### 5.4 Safety Assessment

The proposed change increases maximum speed by 20%. Key safety implications:

1. **Stopping distance:** At 25 km/h with a 0.5 s response time and 0.5 g deceleration, stopping distance ≈ 4.9 m (within the 5 m requirement). At 30 km/h with the same parameters, stopping distance ≈ 6.7 m — exceeding SYS-003. Either the deceleration capability must increase (hardware change) or the stopping distance threshold in SYS-003 must be relaxed (safety argument required).

2. **Pedestrian collision energy:** Kinetic energy at 30 km/h is approximately 44% higher than at 25 km/h. The severity rating of HAZ-002 (pedestrian struck by vehicle) increases from S2 to S3 on the ISO 26262 severity scale, triggering a higher Automotive Safety Integrity Level (ASIL) obligation.

3. **Recommendation:** The CCB should not approve this RFC without a quantitative safety analysis (Analysis report AR-001) demonstrating that the increased speed on the express corridor does not increase residual risk above the tolerable risk threshold defined in the ACSS Safety Plan.

---

#### 5.5 CCB Decision Record

**Meeting date:** 2025-09-21
**Decision:** **Deferred.** RFC-001 is placed in the backlog pending completion of Analysis Report AR-001 (stopping distance and pedestrian severity re-assessment). The RFC will be reconsidered at the Programme Review Board meeting on 2025-11-01.

**Action:** SE Lead to commission AR-001 by 2025-10-15.

---

## 6. Change History Log

| RFC-ID | Date | Description | Decision | Status |
|---|---|---|---|---|
| RFC-001 | 2025-09-14 | Increase max speed to 30 km/h on express corridor | Deferred | Open — pending AR-001 |
