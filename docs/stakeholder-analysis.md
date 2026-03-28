# Stakeholder Analysis — Autonomous Campus Shuttle System

## 1. Purpose

This document identifies all parties with a legitimate interest in the ACSS, describes their primary concerns, and maps each concern to one or more stakeholder needs documented in `requirements/stakeholder-needs.sdoc`. Stakeholder concerns inform requirement priorities and acceptance criteria.

## 2. Stakeholder Identification

| Stakeholder ID | Name | Category | Influence | Interest |
|---|---|---|---|---|
| STK-01 | Students | End User | Low | High |
| STK-02 | Faculty and Staff | End User | Medium | High |
| STK-03 | Campus Operations | Operator | High | High |
| STK-04 | University Safety Office | Regulator (internal) | High | High |
| STK-05 | IT Department | Enabler | Medium | Medium |
| STK-06 | Facilities Management | Enabler | Medium | Medium |
| STK-07 | Disability Services Office | Advocate | Medium | High |
| STK-08 | Emergency Services (Campus) | External Authority | High | Medium |
| STK-09 | Environmental Sustainability Office | Advocate | Low | Medium |
| STK-10 | University Administration | Sponsor | High | Medium |
| STK-11 | Maintenance Personnel | Operator | Medium | Medium |
| STK-12 | External Visitors and Guests | End User | Low | Medium |

## 3. Stakeholder Profiles

### STK-01 — Students

**Role:** Primary passengers. Students travel between campuses for lectures, library access, sporting facilities, and social activities.

**Key concerns:**
- Reliable, frequent service so that late arrivals to lectures are avoided.
- Safe operation in shared pedestrian and cycling spaces.
- Easy boarding, including for those with bicycles or heavy bags.
- Real-time knowledge of vehicle location and expected arrival.

**Linked needs:** SNE-002, SNE-001, SNE-010, SNE-004

---

### STK-02 — Faculty and Staff

**Role:** Regular passengers. Faculty travel between campuses for meetings, teaching, and research. They place higher weight on schedule reliability than on raw frequency.

**Key concerns:**
- Punctuality and schedule predictability.
- Comfortable, professional service environment.
- Notification of disruptions in advance.

**Linked needs:** SNE-002, SNE-004

---

### STK-03 — Campus Operations

**Role:** Operator of the ACSS. Responsible for day-to-day fleet deployment, route management, and first-response to incidents.

**Key concerns:**
- Remote visibility of all vehicles in real time.
- Ability to modify routes or headways in response to events (graduation ceremonies, construction).
- Automated maintenance alerts to reduce downtime.
- Clear incident documentation for insurance and regulatory purposes.

**Linked needs:** SNE-009, SNE-011, SNE-012

---

### STK-04 — University Safety Office

**Role:** Internal safety regulator. Approves the ACSS Safety Case before any passenger service.

**Key concerns:**
- Demonstration that all hazards have been identified and mitigated.
- Compliance with campus speed limits and pedestrian priority rules.
- Reliable emergency stop capability accessible to passengers and remote operators.
- Comprehensive incident logging.

**Linked needs:** SNE-001, SNE-005, SNE-012

---

### STK-05 — IT Department

**Role:** Manages the campus network infrastructure on which the ACSS communications depend.

**Key concerns:**
- Network load from vehicle telemetry must not degrade other campus systems.
- All vehicle communications must be encrypted and comply with university data policy.
- Remote access to fleet systems must be authenticated.

**Linked needs:** SNE-008, SNE-009

---

### STK-06 — Facilities Management

**Role:** Responsible for the physical stop infrastructure, charging infrastructure, and road markings.

**Key concerns:**
- Stops must be weather-protected and clearly signposted.
- Charging infrastructure must be compatible with the vehicle fleet.
- Road markings and kerb geometry must meet vehicle sensor requirements.

**Linked needs:** SNE-010, SNE-003

---

### STK-07 — Disability Services Office

**Role:** Advocates on behalf of passengers with disabilities. Ensures the ACSS meets or exceeds accessibility obligations.

**Key concerns:**
- Full wheelchair accessibility at all stops and in all vehicles.
- Audio and visual announcements for passengers with visual or hearing impairments.
- Sufficient dwell time at stops for passengers with mobility aids.

**Linked needs:** SNE-003, SNE-010

---

### STK-08 — Emergency Services

**Role:** Campus security and first-response teams who may need to interact with or override a vehicle in an emergency.

**Key concerns:**
- Vehicles must yield immediately to emergency vehicles with visual/audible signals.
- Remote operators must be contactable within 30 seconds.
- Vehicle doors must open automatically in a safe-state scenario.

**Linked needs:** SNE-005, SNE-001

---

### STK-09 — Environmental Sustainability Office

**Role:** Tracks campus carbon and energy metrics. The ACSS is part of the university's net-zero commitment.

**Key concerns:**
- Energy consumption per passenger-km must be measurable and reported.
- Route optimisation should minimise idle driving.
- Battery disposal and lifecycle must comply with sustainability policy.

**Linked needs:** SNE-007

---

### STK-10 — University Administration

**Role:** Programme sponsor. Approves the budget and sets strategic objectives. Primarily concerned with reputational and financial risk.

**Key concerns:**
- System must be demonstrably safe before launch (reputational risk).
- Operating costs must remain within budget.
- System should serve as a positive showcase for university innovation.

**Linked needs:** SNE-001, SNE-002, SNE-007

---

### STK-11 — Maintenance Personnel

**Role:** Technicians responsible for vehicle inspection, repair, and software updates.

**Key concerns:**
- Automated alerts for maintenance events (battery health, sensor calibration drift).
- Safe, well-documented procedure for over-the-air software updates.
- Clear fault codes and diagnostic logs to reduce troubleshooting time.

**Linked needs:** SNE-009, SNE-012

---

### STK-12 — External Visitors and Guests

**Role:** Occasional users unfamiliar with the campus and the system.

**Key concerns:**
- Clear and intuitive stop signage and vehicle markings.
- Easily understandable boarding procedure (no prior registration required).
- Announcements in clear English.

**Linked needs:** SNE-010, SNE-004

---

## 4. Stakeholder Influence–Interest Matrix

```
High   │ STK-04  STK-08  │ STK-03  STK-10
       │                 │ STK-01  STK-02
───────┼─────────────────┼──────────────
Low    │ STK-09  STK-12  │ STK-05  STK-06
       │                 │ STK-07  STK-11
       └─────────────────┴──────────────
              Low Interest         High Interest
```

Stakeholders in the high-influence, high-interest quadrant (STK-01, STK-02, STK-03, STK-04, STK-10) are primary stakeholders and their concerns are prioritised in the requirements baseline.

## 5. Stakeholder Concerns Traceability Summary

| Concern | Primary Stakeholders | Linked Stakeholder Need |
|---|---|---|
| Operational safety | STK-01, STK-04, STK-08, STK-10 | SNE-001 |
| Schedule reliability | STK-01, STK-02, STK-10 | SNE-002 |
| Accessibility | STK-07, STK-06 | SNE-003 |
| Real-time information | STK-01, STK-02, STK-12 | SNE-004 |
| Emergency response | STK-04, STK-08 | SNE-005 |
| Weather resilience | STK-03, STK-01 | SNE-006 |
| Energy efficiency | STK-09, STK-10 | SNE-007 |
| Data privacy | STK-05, STK-10 | SNE-008 |
| Remote monitoring | STK-03, STK-11 | SNE-009 |
| Boarding experience | STK-01, STK-07, STK-12 | SNE-010 |
| Route flexibility | STK-03 | SNE-011 |
| Incident reporting | STK-04, STK-03, STK-11 | SNE-012 |
