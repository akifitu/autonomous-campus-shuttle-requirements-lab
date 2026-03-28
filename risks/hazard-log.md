# Hazard Log — Autonomous Campus Shuttle System

## 1. Purpose

This log identifies operational hazards associated with ACSS operation, assesses their severity and likelihood, and links each hazard to the system requirements that mitigate it. The hazard log supports the ACSS Safety Case and must be reviewed and updated at every major programme milestone.

## 2. Risk Classification

**Severity (S):**
| Level | Definition |
|---|---|
| S1 | Minor injury or negligible property damage. |
| S2 | Serious injury to one person or significant property damage. |
| S3 | Life-threatening injury to one or more persons or extensive property damage. |
| S4 | Fatality or multiple life-threatening injuries. |

**Likelihood (L):**
| Level | Definition |
|---|---|
| L1 | Remote — could occur under very unusual circumstances; no precedent in similar systems. |
| L2 | Unlikely — could occur under specific conditions; rare precedent in similar systems. |
| L3 | Possible — could occur during normal operation; occasional precedent. |
| L4 | Likely — expected to occur at some point during the programme operational life. |

**Risk Level = S × L:**
| | L1 | L2 | L3 | L4 |
|---|---|---|---|---|
| **S4** | Medium | High | Critical | Critical |
| **S3** | Low | Medium | High | Critical |
| **S2** | Low | Low | Medium | High |
| **S1** | Negligible | Negligible | Low | Medium |

---

## 3. Hazard Records

---

### HAZ-001 — Vehicle Collision with Pedestrian

**Hazard ID:** HAZ-001
**Hazard Description:** An ACSS vehicle travelling at operational speed collides with a pedestrian who has entered the vehicle's path.
**Operational Scenario:** A student steps onto the road between stops without looking, at a location where the LiDAR field of view is partially obstructed by a parked bicycle rack.
**Severity:** S4 — Potential fatality at speeds above 20 km/h.
**Likelihood (unmitigated):** L3 — Pedestrian incursions into the shuttle corridor are common during peak hours.
**Risk Level (unmitigated):** Critical

**Mitigations:**
1. Speed limit enforcement (SYS-001, NAV-003) limits maximum kinetic energy.
2. Forward obstacle detection ≥ 30 m (SYS-007, SAF-002) provides detection time.
3. Pedestrian right-of-way response (SYS-008, NAV-002) ensures vehicle yields.
4. Maximum stopping distance ≤ 5 m (SYS-003, SAF-001) ensures stop before contact.

**Residual Likelihood (mitigated):** L1 — Four independent layers of mitigation.
**Residual Risk Level:** Low
**Requirement Links:** SYS-001, SYS-003, SYS-007, SYS-008, NAV-002, NAV-003, SAF-001, SAF-002
**Review Date:** 2025-11-01 (after RFC-001 safety analysis — see change-management.md)

---

### HAZ-002 — Vehicle Exceeds Speed Limit

**Hazard ID:** HAZ-002
**Hazard Description:** An ACSS vehicle travels faster than the campus speed limit, increasing the severity of any collision and reducing available reaction time.
**Operational Scenario:** A software fault in the motion control module commands a higher speed than the configured limit; the speed governor fails to intervene.
**Severity:** S3 — Increased collision severity; potential serious injury.
**Likelihood (unmitigated):** L2 — Speed governor failures are rare but have occurred in comparable autonomous vehicle programmes.
**Risk Level (unmitigated):** Medium

**Mitigations:**
1. Speed governor enforcement at the NAV subsystem level (NAV-003) with a hard 27 km/h absolute cut-off.
2. Hardware watchdog (SAF-004) triggers safe-state if autonomy stack enters an unresponsive state.
3. Safe-state transition on uncontrolled acceleration event (SYS-010, SAF-003).

**Residual Likelihood (mitigated):** L1 — Three independent layers; hardware cut-off is independent of software.
**Residual Risk Level:** Low
**Requirement Links:** SYS-001, SYS-010, NAV-003, SAF-003, SAF-004

---

### HAZ-003 — Loss of Vehicle Communication

**Hazard ID:** HAZ-003
**Hazard Description:** A vehicle loses all communication links with the ROC, becoming unmonitorable and unable to receive safe-stop commands from the operator.
**Operational Scenario:** The primary 4G link is lost due to a network outage; the secondary link also fails due to a hardware fault on the vehicle's secondary communication module.
**Severity:** S2 — Vehicle continues operating autonomously without oversight; if a secondary fault then occurs, the ROC cannot intervene.
**Likelihood (unmitigated):** L3 — Individual link failures are likely over the programme life.
**Risk Level (unmitigated):** High

**Mitigations:**
1. Dual independent communication links with automatic failover (SYS-023, FLT-001).
2. Automatic safe-state entry after 90 seconds of total communication loss (SYS-010).
3. ROC alert on failover event (FLT-001) ensures operator is aware of degraded link.

**Residual Likelihood (mitigated):** L1 — Dual link provides redundancy; autonomous safe state is the final backstop.
**Residual Risk Level:** Low
**Requirement Links:** SYS-010, SYS-023, FLT-001

---

### HAZ-004 — Battery Depletion During Revenue Service

**Hazard ID:** HAZ-004
**Hazard Description:** A vehicle's traction battery is fully depleted while the vehicle is carrying passengers between stops, causing the vehicle to stop in the roadway.
**Operational Scenario:** A battery management system calibration error causes the reported SoC to over-read by 25%, masking the actual low-SoC condition; the vehicle does not return to charge and strands passengers.
**Severity:** S1 — Passengers are stranded but not injured. Vehicle becomes a road obstruction for other campus traffic.
**Likelihood (unmitigated):** L2 — BMS calibration errors are infrequent but documented in EV fleets.
**Risk Level (unmitigated):** Low

**Mitigations:**
1. Automated low-SoC return command at 20% SoC (SYS-019) provides margin against calibration errors.
2. Battery state-of-health monitoring with degradation alerts (SYS-017, FLT-002).

**Residual Likelihood (mitigated):** L1
**Residual Risk Level:** Negligible
**Requirement Links:** SYS-019, SYS-017, FLT-002

---

### HAZ-005 — Passenger Trapped During Emergency Stop

**Hazard ID:** HAZ-005
**Hazard Description:** A passenger is unable to exit the vehicle after an emergency stop because the doors do not open automatically.
**Operational Scenario:** An emergency stop is triggered while the vehicle is between stops. A passenger needs to exit but a door actuator fault prevents automatic opening.
**Severity:** S2 — Passenger is confined in a non-moving vehicle; potential panic; delay to emergency services.
**Likelihood (unmitigated):** L2 — Door actuator faults occur in bus fleets at a rate of approximately 0.3% per vehicle-year.
**Risk Level (unmitigated):** Low

**Mitigations:**
1. Safe-state definition requires all doors to open as part of the transition (SYS-010).
2. SAF subsystem monitors door state and escalates if doors fail to open within 3 s of safe-state command (SAF-003).
3. Manual door release handles inside each vehicle (physical design constraint, not captured as a software requirement).

**Residual Likelihood (mitigated):** L1
**Residual Risk Level:** Negligible
**Requirement Links:** SYS-010, SAF-003

---

### HAZ-006 — Unauthorised Remote Access to Vehicle Control

**Hazard ID:** HAZ-006
**Hazard Description:** A malicious actor gains unauthorised access to the ROC or vehicle communication link and issues false control commands.
**Operational Scenario:** An attacker on the campus Wi-Fi intercepts unencrypted vehicle command traffic and replays a stale safe-stop command to disrupt service, or injects a malicious speed command.
**Severity:** S3 — Injected control commands could cause the vehicle to stop unexpectedly in traffic or accelerate unsafely.
**Likelihood (unmitigated):** L2 — Campus networks are publicly accessible to students; the attack surface is realistic.
**Risk Level (unmitigated):** Medium

**Mitigations:**
1. All communications encrypted (SYS-021) — prevents eavesdropping and replay attacks without decryption key.
2. Passenger data anonymisation (SYS-024) limits data exfiltration value.
3. University IT Security Policy v3.2 mandates authenticated access to ROC systems (requirement source for SYS-021).

**Residual Likelihood (mitigated):** L1 — Encrypted communications and authenticated access.
**Residual Risk Level:** Low
**Requirement Links:** SYS-021, SYS-024

---

## 4. Hazard Summary Table

| HAZ ID | Hazard | Unmitigated Risk | Residual Risk | Key Requirements |
|---|---|---|---|---|
| HAZ-001 | Pedestrian collision | Critical | Low | SYS-001, SYS-003, SYS-007, SYS-008 |
| HAZ-002 | Speed limit exceedance | Medium | Low | SYS-001, NAV-003, SAF-004 |
| HAZ-003 | Total communication loss | High | Low | SYS-010, SYS-023, FLT-001 |
| HAZ-004 | Battery depletion in service | Low | Negligible | SYS-019, FLT-002 |
| HAZ-005 | Passenger trapped post e-stop | Low | Negligible | SYS-010, SAF-003 |
| HAZ-006 | Unauthorised remote access | Medium | Low | SYS-021, SYS-024 |
