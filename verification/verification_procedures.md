# Verification Procedures
## Autonomous Campus Shuttle System

**Document:** VER-PROC-001 | **Revision:** 1.0 | **Date:** 2026-04-05

---

## 1. Introduction

This document defines the verification approach, methods, environments, and
completion criteria for the Autonomous Campus Shuttle System (ACSS). Verification
activities demonstrate that the system meets all requirements documented in the
System Requirements Specification (SR-REQ-001) and Subsystem Requirements
Specification (SUB-REQ-001).

### 1.1 Verification Methods

Four verification methods are used, consistent with standard systems engineering
practice (ISO/IEC/IEEE 15288, INCOSE SE Handbook):

| Method | Definition | When Used |
|--------|-----------|-----------|
| **Test** | Execute the system or subsystem under defined conditions and measure quantifiable outputs against acceptance criteria. | Quantitative performance requirements (speeds, distances, latencies). |
| **Demonstration** | Operate the system under representative conditions and observe qualitative behavior. No instrumented measurement required. | Functional capabilities, operational procedures, human factors. |
| **Inspection** | Examine physical hardware, design documentation, drawings, or specifications without operation. | Physical design compliance (dimensions, materials, markings). |
| **Analysis** | Apply mathematical, computational, or logical analysis to demonstrate requirement compliance. | Statistical requirements, worst-case analyses, capacity calculations. |

### 1.2 Verification Levels

Verification is performed at three levels:

1. **Subsystem Verification** — Verifies SUB-xxx requirements on individual subsystems
   (benchtop or HIL environment).
2. **System Integration Verification** — Verifies SR-xxx requirements on the integrated
   system in a controlled environment.
3. **Operational Qualification** — Final verification on the actual campus route under
   representative operational conditions.

---

## 2. Verification Environment Requirements

### 2.1 Controlled Test Environment

A dedicated test area of minimum 100 m × 50 m on paved surface is required for:
- Emergency braking tests (TC-001, TC-006, TC-015)
- Speed limit enforcement tests (TC-002, TC-003)
- Geofence boundary tests (TC-007)
- Door interlock tests (TC-011)

**Environment setup requirements:**
- Surface: Dry paved, minimum 100 m unobstructed
- Safety barriers: 2 m beyond all test stop zones
- Remote E-STOP operator: One dedicated operator with remote console at all times
- Communication: Two-way radio between test conductor and E-STOP operator
- Medical support: First aid kit on-site; emergency services contact pre-notified

### 2.2 Laboratory / Bench Environment

Required for:
- LiDAR characterization (TC-010)
- Hash chain integrity (TC-014)
- Cybersecurity tests (TC-009)
- CAN bus analysis (TC-011, partially)

**Setup requirements:**
- Calibrated measurement instruments (oscilloscope, spectrum analyzer, laser rangefinder)
- Isolated network segment for cybersecurity testing
- Calibration certificates current for all measurement equipment

### 2.3 Campus Route (Operational)

Required for:
- Remote operations demonstration (TC-004)
- V2X latency test (TC-008)
- Real-time information test (TC-013)
- GNSS-denied localization (TC-012)
- Graceful degradation tests (TC-003, TC-005)

**Campus route prerequisites:**
- Route cleared of non-test traffic during test windows
- Adjacent pedestrian areas cordoned off with visible barriers
- Campus security notified 24 hours in advance
- University safety officer sign-off obtained before each session

---

## 3. Verification Procedures by Requirement

### 3.1 Safety Requirements (Critical Priority)

#### SR-001: Collision Avoidance
**Method:** Test (TC-001)
**Responsible:** Verification Engineer, Safety Officer
**Prerequisites:** TC-010 (LiDAR performance) passed; vehicle mechanically inspected
**Success condition:** Three consecutive stopping distance measurements <= 5 m
**Failure handling:** If any run fails, halt testing, diagnose perception or braking
root cause, implement corrective action, re-run all 3 tests from the beginning

#### SR-002: Operational Speed Limit
**Method:** Test (TC-002)
**Responsible:** Verification Engineer
**Prerequisites:** Drive-by-Wire CAN integration verified
**Success condition:** 10/10 runs show no exceedance of 25 km/h
**Failure handling:** Single failure requires review of speed limiter configuration
and re-test of 10 additional runs

#### SR-011: Multi-Sensor Fault Safe Stop
**Method:** Test (TC-006)
**Responsible:** Verification Engineer, Systems Safety Engineer
**Prerequisites:** TC-005 (single sensor degradation) passed
**Success condition:** 5/5 runs stop within 30 m; authenticated reset required to resume
**Failure handling:** Stop distance or reset behavior failure — escalate to subsystem
integration review before re-test

#### SR-012: Remote Emergency Stop
**Method:** Demonstration (TC-004)
**Responsible:** Test Conductor, OC Operator
**Prerequisites:** V2X communication link verified; NTP clocks synchronized
**Success condition:** All 3 demonstrations achieve stop within 5 s
**Failure handling:** If latency > 5 s, investigate V2X link and command processing;
do not repeat demonstration until root cause identified and corrected

#### SR-019: Geofence Enforcement
**Method:** Test (TC-007)
**Responsible:** Verification Engineer, Safety Officer
**Prerequisites:** Geofence digital boundary uploaded and confirmed; RTK-GPS active
**Success condition:** 10/10 trials stop before boundary crossing
**Failure handling:** Any boundary crossing terminates testing; safety incident review required

---

### 3.2 Performance Requirements

#### SR-003: Route Adherence
**Method:** Test
**Procedure:** RTK-GPS data collected over 5 complete route traversals; lateral
deviation from planned centerline computed at 10 Hz; 95th percentile deviation
compared to 0.5 m (straight) and 1.0 m (curve) thresholds
**Analysis tool:** Python script in `src/` for post-processing RTK-GPS logs
**Pass criteria:** 95th percentile lateral deviation within thresholds in all 5 runs

#### SR-015: Localization Accuracy
**Method:** Test (TC-012)
**Procedure:** See TC-012. RMS error computation from synchronized logs
**Tools:** Python scipy.stats; custom localization error analysis script
**Pass criteria:** RMS <= 0.1 m under GNSS-available conditions; <= 0.2 m under GNSS-denied

#### SR-016: V2X Communication Latency
**Method:** Test (TC-008)
**Procedure:** 1000 message round-trip analysis; 99th percentile latency computed
**Tools:** Wireshark, tshark command-line capture; timestamp processing script
**Pass criteria:** 99th percentile <= 100 ms on both DSRC and C-V2X interfaces

---

### 3.3 Compliance Requirements (Inspection)

#### SR-005: ADA Compliance — Boarding and Alighting
**Method:** Inspection
**Responsible:** Accessibility Compliance Officer, Systems Engineer
**Procedure:**
1. With ramp deployed, measure slope using calibrated digital inclinometer at
   three points along ramp center.
2. Measure clear boarding width at narrowest point using calibrated steel tape.
3. Document measurements with photographs.
4. Review ramp deployment cycle time (motorized deployment must complete within 30 s).

**Acceptance criteria:**
- Slope <= 12.5% (7.1 degrees) at all three measurement points
- Clear width >= 0.9 m (900 mm) at narrowest point
- Deployment cycle <= 30 seconds

#### SR-006: Zero Direct Emissions
**Method:** Inspection
**Responsible:** Vehicle Systems Engineer
**Procedure:**
1. Review vehicle design drawings for drivetrain specification.
2. Physical inspection of engine bay / motor compartment — confirm no combustion
   engine or fuel storage tank.
3. Confirm battery pack specification documents show traction energy source.
4. Review BMS specifications for battery capacity >= design requirement.

**Acceptance criteria:** No combustion components present; battery documentation complete

---

### 3.4 Security Requirements

#### SR-008: Cybersecurity — Authentication
**Method:** Test (TC-009)
**Responsible:** Cybersecurity Engineer, Systems Engineer
**Prerequisites:** Authorized penetration test approval from IT Security
**Procedure:** See TC-009. Tests cover unsigned commands, invalid certificates,
revoked certificates, and raw TCP connections.
**Pass criteria:** Zero vehicle response to any unauthenticated command; all
rejections logged; no unencrypted communication established

---

### 3.5 Analysis-Based Verification

#### SR-004: Service Availability
**Method:** Analysis
**Responsible:** Systems Engineer, Operations
**Procedure:**
1. Collect operational logs from 30-day initial deployment period.
2. Identify and categorize all downtime events (scheduled maintenance vs. unscheduled).
3. Compute availability = (scheduled hours - unscheduled downtime) / scheduled hours.
4. Average across fleet (3 vehicles).
5. Compare to 95% threshold.

**Data sources:** Vehicle operational logs, OC dispatch records, maintenance logs
**Analysis tool:** Python script in `src/report_generator.py`

#### SR-020: Data Logging and Event Recording
**Method:** Analysis
**Responsible:** Systems Engineer
**Procedure:**
1. Review onboard storage architecture design documentation.
2. Calculate storage capacity: (logging rate bytes/s) × (72 hours × 3600 s/hr).
3. Confirm NVMe SSD capacity >= calculated requirement.
4. Verify hash chain implementation via TC-014.
5. Review tamper-evidence mechanism design specification.

**Pass criteria:** Storage capacity >= 72-hour requirement by analysis; hash chain verified by test

---

## 4. Verification Completion Criteria

All requirements shall have an associated verification record with the following
completed fields before the system is considered verified:

| Field | Description |
|-------|-------------|
| Requirement ID | Traceable to SR-xxx or SUB-xxx |
| Test Case / Procedure ID | Reference to TC-xxx or procedure section |
| Verification Method | Test / Demonstration / Inspection / Analysis |
| Verification Date | Date test/inspection/analysis performed |
| Responsible Engineer | Name and signature |
| Safety Officer Witness | Name and signature (for Critical priority tests) |
| Raw Data Reference | Log file location, photo reference, or document ID |
| Result | PASS / FAIL / CONDITIONAL PASS |
| Disposition | If FAIL or CONDITIONAL PASS: corrective action record reference |

---

## 5. Non-Conformance Handling

When a verification result is FAIL:

1. **Stop** further testing that depends on the failed requirement.
2. **Document** the failure in the Non-Conformance Report (NCR) with observed values,
   expected values, and measurement method.
3. **Diagnose** root cause via subsystem-level investigation.
4. **Implement** corrective action with documented change justification.
5. **Re-verify** from the beginning of the full test sequence for the affected requirement.
6. **Escalate** to Systems Engineering Lead if root cause cannot be identified within
   5 working days.

---

## 6. Verification Schedule Overview

| Phase | Activities | Duration | Gate |
|-------|-----------|----------|------|
| Phase 1: Subsystem | Bench tests for LiDAR, CAN, security | 4 weeks | All Critical SUB requirements verified |
| Phase 2: Integration | All system-level tests in controlled area | 6 weeks | All Critical SR requirements verified |
| Phase 3: Operational Qualification | Campus route tests, operational demonstration | 4 weeks | All requirements verified; no open NCRs on Critical items |
| Phase 4: Acceptance Review | Board review of verification records | 1 week | University safety officer sign-off |
