# Risk Register — Autonomous Campus Shuttle System

## 1. Purpose

This register tracks programme-level risks that could affect the cost, schedule, quality, or safety objectives of the ACSS. Safety risks related to vehicle operation are captured in `risks/hazard-log.md`; this register focuses on programme execution risks.

## 2. Risk Scoring

**Probability (P):**
| Score | Probability | Description |
|---|---|---|
| 1 | < 10% | Very unlikely |
| 2 | 10–30% | Unlikely |
| 3 | 30–60% | Possible |
| 4 | 60–85% | Likely |
| 5 | > 85% | Almost certain |

**Impact (I):**
| Score | Description |
|---|---|
| 1 | Negligible effect on programme objectives |
| 2 | Minor schedule or cost deviation (<5%) |
| 3 | Significant schedule or cost deviation (5–15%) or quality degradation |
| 4 | Major schedule or cost deviation (>15%) or partial scope reduction |
| 5 | Programme failure or serious safety incident |

**Risk Score = P × I; Threshold: ≥ 12 = Red; 6–11 = Amber; ≤ 5 = Green**

---

## 3. Risk Records

---

### RSK-001 — Sensor Performance Insufficient for Rain Condition

**Risk ID:** RSK-001
**Title:** LiDAR Performance Below Threshold in Rain
**Category:** Technical
**Description:** The selected LiDAR sensor does not achieve the required 20 m detection range in 25 mm/hour rain (SYS-007, SAF-002), requiring a sensor upgrade or additional sensing modality.
**Trigger:** Subsystem test TC-006 fails the rain condition.
**Probability:** 3 (possible — rain performance is often the hardest sensor specification to meet)
**Impact:** 4 (major — would require sensor procurement change and re-test; 2–3 month delay)
**Risk Score:** 12 (Red)
**Owner:** Autonomy Systems Team Lead
**Mitigation:**
1. Require sensor vendor to provide rain-condition test data from independent laboratory before procurement decision.
2. Include radar as a supplementary sensing modality in the system architecture to provide rain-penetrating detection.
3. Define a fallback service policy (reduced-speed operation in rain) that remains within the requirement envelope.
**Contingency:** If TC-006 rain condition fails, activate radar supplementation; re-test within 6 weeks.
**Status:** Open
**Linked Requirements:** SYS-007, SYS-009, SAF-002

---

### RSK-002 — Positioning Accuracy Below Threshold Near Buildings

**Risk ID:** RSK-002
**Title:** GNSS Multipath Degradation Near Campus Buildings
**Category:** Technical
**Description:** Several stops on the campus route are adjacent to tall stone buildings that create GNSS multipath errors exceeding the 0.5 m RMS threshold in SYS-002.
**Trigger:** TC-002 fails at stop locations adjacent to the Humanities Building (North Campus).
**Probability:** 3 (possible — multipath in urban canyons is a known GNSS limitation)
**Impact:** 3 (significant — may require additional infrastructure such as roadside reference beacons)
**Risk Score:** 9 (Amber)
**Owner:** Navigation Systems Engineer
**Mitigation:**
1. Conduct a GNSS survey of all stop locations before final sensor specification freeze.
2. Supplement GNSS with high-density road markings and camera-based lane detection to improve near-stop positioning.
3. Increase INS quality specification to extend the dead-reckoning accuracy budget.
**Contingency:** Install roadside RTK reference beacons at the two most problematic stops; estimated cost £12,000.
**Status:** Open
**Linked Requirements:** SYS-002, NAV-001, NAV-004

---

### RSK-003 — Regulatory Approval Delay

**Risk ID:** RSK-003
**Title:** University Safety Case Approval Takes Longer than Planned
**Category:** Programme
**Description:** The University Safety Office requires additional evidence beyond what is currently planned in the verification campaign before approving revenue service, extending the programme timeline.
**Trigger:** Safety Office requests additional test evidence after reviewing the initial Safety Case submission.
**Probability:** 2 (unlikely — early engagement with the Safety Office has been initiated)
**Impact:** 4 (major — delays revenue service start date; affects programme ROI calculation)
**Risk Score:** 8 (Amber)
**Owner:** Systems Engineering Lead
**Mitigation:**
1. Engage Safety Office as a stakeholder from requirements baseline stage (already in progress).
2. Share verification strategy and test case plan with Safety Office before any test begins.
3. Schedule an interim Safety Case review at 50% verification completion.
**Contingency:** Pre-identify two senior independent safety engineers available to perform an expedited independent review if required.
**Status:** Open
**Linked Requirements:** All SAFETY-priority requirements

---

### RSK-004 — Over-the-Air Update Introduces Regression

**Risk ID:** RSK-004
**Title:** OTA Software Update Causes Safety Regression
**Category:** Technical / Safety
**Description:** A software update deployed via the OTA mechanism (FLT-003) introduces a regression in a safety-critical function (e.g., speed governor or obstacle detection), which is not caught by the post-installation self-test.
**Trigger:** An incident during operation is traced to a recently deployed OTA update.
**Probability:** 2 (unlikely — OTA integrity check and rollback are specified in FLT-003)
**Impact:** 5 (catastrophic — a safety regression in an operational vehicle could cause a HAZ-001 or HAZ-002 event)
**Risk Score:** 10 (Amber)
**Owner:** Software Engineering Lead
**Mitigation:**
1. FLT-003 requires cryptographic hash verification before installation.
2. Post-installation self-test must include all SAFETY-priority function smoke tests before vehicle enters service.
3. OTA updates to safety-critical modules (SAF, NAV core) must be approved by the Safety Office before deployment.
4. Stage rollout: deploy to one vehicle for 48 hours before fleet-wide release.
**Contingency:** Automated rollback (FLT-003) restores previous version within 10 minutes if self-test fails.
**Status:** Open
**Linked Requirements:** FLT-003, SYS-017, all SAFETY-priority requirements

---

### RSK-005 — Communication Infrastructure Coverage Gap

**Risk ID:** RSK-005
**Title:** 4G/5G Coverage Insufficient on Part of Campus Route
**Category:** Infrastructure
**Description:** A survey reveals that 4G/5G signal strength is below the minimum required for reliable telematics on the 800 m segment of the route passing through a low-signal zone between the Central and South campuses.
**Trigger:** Communication reliability testing reveals link drops > 10% of observations in the affected zone.
**Probability:** 3 (possible — initial coverage mapping is not yet complete)
**Impact:** 3 (significant — may require installation of 4G repeater or roadside access points; cost and schedule impact)
**Risk Score:** 9 (Amber)
**Owner:** IT Department (STK-05)
**Mitigation:**
1. Conduct full 4G/5G signal survey of entire route before vehicle commissioning.
2. Evaluate campus-installed roadside unit (RSU) mesh as the secondary communication channel (as permitted by SYS-023).
3. Confirm that the 90-second communication loss safe-state trigger (SYS-010) covers the expected maximum transit time through any low-signal zone.
**Contingency:** Install 4G repeater in the low-coverage zone; estimated lead time 8 weeks.
**Status:** Open
**Linked Requirements:** SYS-010, SYS-023, FLT-001

---

## 4. Risk Summary

| Risk ID | Title | P | I | Score | RAG | Owner | Status |
|---|---|---|---|---|---|---|---|
| RSK-001 | LiDAR rain performance | 3 | 4 | 12 | Red | Autonomy Systems Lead | Open |
| RSK-002 | GNSS multipath near buildings | 3 | 3 | 9 | Amber | Navigation Engineer | Open |
| RSK-003 | Regulatory approval delay | 2 | 4 | 8 | Amber | SE Lead | Open |
| RSK-004 | OTA update safety regression | 2 | 5 | 10 | Amber | Software Lead | Open |
| RSK-005 | 4G/5G coverage gap | 3 | 3 | 9 | Amber | IT Department | Open |

**No Green risks** — All programme risks are currently Amber or Red. A risk review meeting is scheduled for 2025-10-15.
