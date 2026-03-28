# Glossary — Autonomous Campus Shuttle System

All terms used in ACSS requirements and design documents are defined here. Where an industry standard definition exists, it is cited. Programme-specific definitions take precedence over general usage when in conflict.

---

| Term | Definition | Source |
|---|---|---|
| **ACSS** | Autonomous Campus Shuttle System — the complete sociotechnical system including vehicles, stop infrastructure, fleet management software, and remote operations centre. | Programme-specific |
| **Allocation** | The assignment of a system requirement to one or more subsystems, hardware items, or software items responsible for satisfying it. | ISO/IEC/IEEE 15288 |
| **Autonomy Stack** | The integrated suite of perception, planning, and control software running on each shuttle vehicle. | Programme-specific |
| **Baseline** | A formally approved and configuration-managed version of a requirements document. Changes to a baselined document must follow the change management process. | INCOSE SE Handbook |
| **Bidirectional Traceability** | The property of a requirement set whereby every higher-level requirement can be traced downward to child requirements (forward traceability) and every child requirement can be traced upward to a parent (backward traceability). | ISO/IEC/IEEE 29148 |
| **COTS** | Commercial Off-The-Shelf — hardware or software procured as a pre-existing product without modification. | Programme-specific |
| **Derived Requirement** | A requirement that is not directly stated by a stakeholder but emerges from design decisions or system architecture choices. | ISO/IEC/IEEE 29148 |
| **Dwell Time** | The time a shuttle vehicle spends stationary at a stop with doors open, allowing passengers to board and alight. | Programme-specific |
| **FLT** | Fleet Management Subsystem — responsible for remote monitoring, telematics, route dispatch, and software updates. | Programme-specific |
| **Geofence** | A virtual geographic boundary defined by GPS coordinates within which the ACSS is authorised to operate autonomously. | Programme-specific |
| **GNSS** | Global Navigation Satellite System — collective term for satellite positioning systems (GPS, GLONASS, Galileo, BeiDou). | Programme-specific |
| **HARA** | Hazard Analysis and Risk Assessment — a structured method for identifying operational hazards, estimating severity and exposure, and deriving safety goals. Referenced from ISO 26262 and UL 4600. | ISO 26262, UL 4600 |
| **Hazard** | A condition or event that could, under certain circumstances, lead to a harmful outcome for people, property, or the environment. | MIL-STD-882E |
| **INS** | Inertial Navigation System — a sensor system that tracks position and orientation through dead-reckoning using accelerometers and gyroscopes. | Programme-specific |
| **LiDAR** | Light Detection and Ranging — an active sensor that emits laser pulses and measures return times to generate 3D point clouds of the environment. | Programme-specific |
| **NAV** | Navigation and Control Subsystem — responsible for vehicle positioning, path planning, and motion execution. | Programme-specific |
| **ODD** | Operational Design Domain — the specific conditions under which a given automated driving system is designed to function. | SAE J3016 |
| **Parent Link** | A reference field in a requirement record that points to the higher-level requirement from which the current requirement is derived or allocated. | Programme-specific |
| **PIF** | Passenger Interface Subsystem — responsible for boarding aids, onboard announcements, passenger counting, and stop requests. | Programme-specific |
| **Priority** | A classification of a requirement's criticality: `SAFETY` (must be satisfied before revenue service), `MANDATORY` (must be satisfied at system acceptance), `DESIRABLE` (should be satisfied if resources permit). | Programme-specific |
| **ROC** | Remote Operations Centre — the staffed facility from which operators monitor all vehicles and issue override commands. | Programme-specific |
| **SAF** | Safety and Emergency Response Subsystem — responsible for emergency stop actuation, obstacle detection, fault detection, and safe-state management. | Programme-specific |
| **Safe State** | A system condition in which the vehicle is stationary, doors are open, propulsion is disabled, and hazard lights are active. The ACSS transitions to the safe state automatically upon certain fault conditions. | Programme-specific |
| **SAE Level 4** | An automation level defined by SAE J3016 at which the vehicle can perform all driving tasks within the ODD without human intervention; human override is possible but not required during normal operation. | SAE J3016 |
| **Shall** | Mandatory requirement — the system must satisfy this condition without exception. | ISO/IEC/IEEE 29148 |
| **Should** | A recommendation or desirable property — the system ought to satisfy this condition but deviation is permissible with documented rationale. | ISO/IEC/IEEE 29148 |
| **SNE** | Stakeholder Need — a high-level expression of a stakeholder's concern, want, or expectation. SNE records are not directly verifiable; they are decomposed into system requirements. | Programme-specific |
| **Status** | The current lifecycle state of a requirement: `Draft`, `Active`, `Deferred`, or `Deleted`. | Programme-specific |
| **StrictDoc** | An open-source document-based requirements management tool using a structured plain-text grammar. The `.sdoc` file format used in this repository is compatible with StrictDoc's grammar. | StrictDoc project |
| **SYS** | System Requirement — a shall statement allocated to the ACSS as a whole, derived from one or more SNE records. | Programme-specific |
| **Traceability Matrix** | A table mapping requirements across levels (SNE → SYS → subsystem) and to verification artefacts (test cases). | ISO/IEC/IEEE 29148 |
| **Verification** | The process of confirming, through objective evidence, that a requirement has been satisfied. Methods include Test, Analysis, Inspection, and Demonstration. | ISO/IEC/IEEE 15288 |
| **Verification Method** | One of four standard approaches: **T** = Test (execute and measure), **A** = Analysis (calculation or simulation), **I** = Inspection (visual or dimensional check), **D** = Demonstration (show that a function works without measurement). | MIL-STD-961 |
