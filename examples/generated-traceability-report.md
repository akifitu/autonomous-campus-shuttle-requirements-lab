# ACSS Traceability and Coverage Report

_Generated: 2026-03-27 23:46 UTC_

---

## 1. Requirements Count by Type and Status

### Stakeholder Need
| Status | Count |
|---|---|
| Active | 12 |

### Subsystem Requirement (Fleet Management)
| Status | Count |
|---|---|
| Active | 4 |

### Subsystem Requirement (Navigation)
| Status | Count |
|---|---|
| Active | 4 |

### Subsystem Requirement (Passenger Interface)
| Status | Count |
|---|---|
| Active | 4 |

### Subsystem Requirement (Safety)
| Status | Count |
|---|---|
| Active | 4 |

### System Requirement
| Status | Count |
|---|---|
| Active | 24 |

**Total requirements in baseline: 52**

---

## 2. Traceability Summary

### SNE → SYS Traceability

| SNE UID | Title | Derived SYS Requirements |
|---|---|---|
| SNE-001 | Safe Autonomous Operation | SYS-001, SYS-002, SYS-003, SYS-007, SYS-008 |
| SNE-002 | Reliable and Punctual Service | SYS-004, SYS-005 |
| SNE-003 | Full Accessibility for Passengers with Disabilities | SYS-011, SYS-012 |
| SNE-004 | Real-Time Service Information | SYS-013, SYS-014 |
| SNE-005 | Emergency Stop Capability | SYS-006, SYS-010 |
| SNE-006 | Weather-Resilient Operation | SYS-009 |
| SNE-007 | Energy Efficiency and Sustainability Reporting | SYS-019, SYS-020 |
| SNE-008 | Passenger Data Privacy | SYS-021, SYS-024 |
| SNE-009 | Remote Fleet Monitoring and Management | SYS-016, SYS-017, SYS-023 |
| SNE-010 | Seamless and Intuitive Boarding Experience | SYS-015 |
| SNE-011 | Route Flexibility for Campus Events | SYS-018 |
| SNE-012 | Automated Incident Reporting | SYS-022 |

### SYS → Subsystem Traceability

| SYS UID | Title | Subsystem Requirements |
|---|---|---|
| SYS-001 | Maximum Operational Speed | NAV-003 |
| SYS-002 | Vehicle Positioning Accuracy | NAV-001, NAV-004 |
| SYS-003 | Maximum Stopping Distance | _None_ |
| SYS-004 | Schedule Adherence | _None_ |
| SYS-005 | System Availability | _None_ |
| SYS-006 | Passenger-Accessible Emergency Stop | SAF-001 |
| SYS-007 | Forward Obstacle Detection Range | NAV-002, SAF-002 |
| SYS-008 | Pedestrian Right-of-Way Response | _None_ |
| SYS-009 | Weather Operating Envelope | _None_ |
| SYS-010 | Automatic Safe-State Entry | SAF-003, SAF-004 |
| SYS-011 | Wheelchair-Accessible Boarding | PIF-001 |
| SYS-012 | Audio and Visual Stop Announcements | PIF-002, PIF-004 |
| SYS-013 | Real-Time Arrival Display at Stops | _None_ |
| SYS-014 | Passenger Mobile Application Integration | _None_ |
| SYS-015 | Passenger Capacity Monitoring | PIF-003 |
| SYS-016 | Remote Fleet Monitoring Dashboard | FLT-004 |
| SYS-017 | Automated Maintenance Scheduling | FLT-003 |
| SYS-018 | Route Reconfiguration Lead Time | _None_ |
| SYS-019 | Battery State-of-Charge Monitoring | FLT-002 |
| SYS-020 | Energy Consumption Reporting | _None_ |
| SYS-021 | Encryption of Data in Transit | _None_ |
| SYS-022 | Automated Incident Logging | _None_ |
| SYS-023 | Communication Redundancy | FLT-001 |
| SYS-024 | Passenger Data Anonymisation | _None_ |

---

## 3. Missing-Link Warnings

**No missing or broken links detected.** All traceability links are valid.


---

## 4. Verification Coverage Report

| SYS UID | Title | Priority | Subsystem Allocated | In Matrix | Method | Status | Test Cases |
|---|---|---|---|---|---|---|---|
| SYS-001 | Maximum Operational Speed | SAFETY | Yes | Yes | T | Planned | TC-001 |
| SYS-002 | Vehicle Positioning Accuracy | MANDATORY | Yes | Yes | T | Planned | TC-002 |
| SYS-003 | Maximum Stopping Distance | SAFETY | **NO** | Yes | T | Planned | TC-003 |
| SYS-004 | Schedule Adherence | MANDATORY | **NO** | Yes | A | Planned | TC-004 |
| SYS-005 | System Availability | MANDATORY | **NO** | Yes | A | Planned |  |
| SYS-006 | Passenger-Accessible Emergency Stop | SAFETY | Yes | Yes | D | Planned | TC-005 |
| SYS-007 | Forward Obstacle Detection Range | SAFETY | Yes | Yes | T | Planned | TC-006 |
| SYS-008 | Pedestrian Right-of-Way Response | SAFETY | **NO** | Yes | T | Planned | TC-007 |
| SYS-009 | Weather Operating Envelope | MANDATORY | **NO** | Yes | T | Planned | TC-008 |
| SYS-010 | Automatic Safe-State Entry | SAFETY | Yes | Yes | T | Planned | TC-009 TC-010 |
| SYS-011 | Wheelchair-Accessible Boarding | MANDATORY | Yes | Yes | D | Planned | TC-011 |
| SYS-012 | Audio and Visual Stop Announcements | MANDATORY | Yes | Yes | T | Planned | TC-012 |
| SYS-013 | Real-Time Arrival Display at Stops | MANDATORY | **NO** | Yes | T | Planned | TC-013 |
| SYS-014 | Passenger Mobile Application Integration | MANDATORY | **NO** | Yes | I | Planned |  |
| SYS-015 | Passenger Capacity Monitoring | MANDATORY | Yes | Yes | T | Planned | TC-014 |
| SYS-016 | Remote Fleet Monitoring Dashboard | MANDATORY | Yes | Yes | T | Planned | TC-015 |
| SYS-017 | Automated Maintenance Scheduling | DESIRABLE | Yes | Yes | D | Planned |  |
| SYS-018 | Route Reconfiguration Lead Time | MANDATORY | **NO** | Yes | D | Planned |  |
| SYS-019 | Battery State-of-Charge Monitoring | MANDATORY | Yes | Yes | D | Planned |  |
| SYS-020 | Energy Consumption Reporting | DESIRABLE | **NO** | Yes | I | Planned |  |
| SYS-021 | Encryption of Data in Transit | MANDATORY | **NO** | Yes | I | Planned |  |
| SYS-022 | Automated Incident Logging | SAFETY | **NO** | Yes | T | Planned |  |
| SYS-023 | Communication Redundancy | SAFETY | Yes | Yes | T | Planned |  |
| SYS-024 | Passenger Data Anonymisation | MANDATORY | **NO** | Yes | I | Planned |  |

**SYS requirements without subsystem allocation: 12**
**SYS requirements not in verification matrix: 0**

---

## 5. Full Requirement Index

| UID | Type | Title | Status | Priority | Parent | Verification |
|---|---|---|---|---|---|---|
| FLT-001 | FLT | Primary and Secondary Telematics Link | Active | SAFETY | SYS-023 | T |
| FLT-002 | FLT | Battery Management System Integration | Active | MANDATORY | SYS-019 | D |
| FLT-003 | FLT | Over-the-Air Software Update Capability | Active | DESIRABLE | SYS-017 | D |
| FLT-004 | FLT | GPS Tracking and Telemetry Uplink | Active | MANDATORY | SYS-016 | T |
| NAV-001 | NAV | GNSS and INS Sensor Fusion | Active | MANDATORY | SYS-002 | T |
| NAV-002 | NAV | Dynamic Obstacle Avoidance Path Planning | Active | SAFETY | SYS-007 | T |
| NAV-003 | NAV | Dual-Profile Speed Governor | Active | SAFETY | SYS-001 | T |
| NAV-004 | NAV | Lane-Keeping within Mapped Corridor | Active | MANDATORY | SYS-002 | T |
| PIF-001 | PIF | Kneeling Suspension Actuator | Active | MANDATORY | SYS-011 | D |
| PIF-002 | PIF | Onboard Audio Announcement System | Active | MANDATORY | SYS-012 | T |
| PIF-003 | PIF | Passenger Counting Sensor | Active | MANDATORY | SYS-015 | T |
| PIF-004 | PIF | Passenger Stop Request Button | Active | DESIRABLE | SYS-012 | D |
| SAF-001 | SAF | Emergency Stop Actuator Response Time | Active | SAFETY | SYS-006 | T |
| SAF-002 | SAF | LiDAR-Based Obstacle Classification | Active | SAFETY | SYS-007 | T |
| SAF-003 | SAF | Autonomous Safe-State Transition on Fault | Active | SAFETY | SYS-010 | T |
| SAF-004 | SAF | Control System Watchdog Timer | Active | SAFETY | SYS-010 | T |
| SNE-001 | SNE | Safe Autonomous Operation | Active | — | — | N/A — stakeholder need; verified through derived system requirements. |
| SNE-002 | SNE | Reliable and Punctual Service | Active | — | — | N/A — stakeholder need. |
| SNE-003 | SNE | Full Accessibility for Passengers with Disabilities | Active | — | — | N/A — stakeholder need. |
| SNE-004 | SNE | Real-Time Service Information | Active | — | — | N/A — stakeholder need. |
| SNE-005 | SNE | Emergency Stop Capability | Active | — | — | N/A — stakeholder need. |
| SNE-006 | SNE | Weather-Resilient Operation | Active | — | — | N/A — stakeholder need. |
| SNE-007 | SNE | Energy Efficiency and Sustainability Reporting | Active | — | — | N/A — stakeholder need. |
| SNE-008 | SNE | Passenger Data Privacy | Active | — | — | N/A — stakeholder need. |
| SNE-009 | SNE | Remote Fleet Monitoring and Management | Active | — | — | N/A — stakeholder need. |
| SNE-010 | SNE | Seamless and Intuitive Boarding Experience | Active | — | — | N/A — stakeholder need. |
| SNE-011 | SNE | Route Flexibility for Campus Events | Active | — | — | N/A — stakeholder need. |
| SNE-012 | SNE | Automated Incident Reporting | Active | — | — | N/A — stakeholder need. |
| SYS-001 | SYS | Maximum Operational Speed | Active | SAFETY | SNE-001 | T |
| SYS-002 | SYS | Vehicle Positioning Accuracy | Active | MANDATORY | SNE-001 | T |
| SYS-003 | SYS | Maximum Stopping Distance | Active | SAFETY | SNE-001 | T |
| SYS-004 | SYS | Schedule Adherence | Active | MANDATORY | SNE-002 | A |
| SYS-005 | SYS | System Availability | Active | MANDATORY | SNE-002 | A |
| SYS-006 | SYS | Passenger-Accessible Emergency Stop | Active | SAFETY | SNE-005 | D |
| SYS-007 | SYS | Forward Obstacle Detection Range | Active | SAFETY | SNE-001 | T |
| SYS-008 | SYS | Pedestrian Right-of-Way Response | Active | SAFETY | SNE-001 | T |
| SYS-009 | SYS | Weather Operating Envelope | Active | MANDATORY | SNE-006 | T |
| SYS-010 | SYS | Automatic Safe-State Entry | Active | SAFETY | SNE-005 | T |
| SYS-011 | SYS | Wheelchair-Accessible Boarding | Active | MANDATORY | SNE-003 | D |
| SYS-012 | SYS | Audio and Visual Stop Announcements | Active | MANDATORY | SNE-003 | T |
| SYS-013 | SYS | Real-Time Arrival Display at Stops | Active | MANDATORY | SNE-004 | T |
| SYS-014 | SYS | Passenger Mobile Application Integration | Active | MANDATORY | SNE-004 | I |
| SYS-015 | SYS | Passenger Capacity Monitoring | Active | MANDATORY | SNE-010 | T |
| SYS-016 | SYS | Remote Fleet Monitoring Dashboard | Active | MANDATORY | SNE-009 | T |
| SYS-017 | SYS | Automated Maintenance Scheduling | Active | DESIRABLE | SNE-009 | D |
| SYS-018 | SYS | Route Reconfiguration Lead Time | Active | MANDATORY | SNE-011 | D |
| SYS-019 | SYS | Battery State-of-Charge Monitoring | Active | MANDATORY | SNE-007 | D |
| SYS-020 | SYS | Energy Consumption Reporting | Active | DESIRABLE | SNE-007 | I |
| SYS-021 | SYS | Encryption of Data in Transit | Active | MANDATORY | SNE-008 | I |
| SYS-022 | SYS | Automated Incident Logging | Active | SAFETY | SNE-012 | T |
| SYS-023 | SYS | Communication Redundancy | Active | SAFETY | SNE-009 | T |
| SYS-024 | SYS | Passenger Data Anonymisation | Active | MANDATORY | SNE-008 | I |
