# Requirements Writing Guidelines — ACSS

## 1. Purpose

This document establishes the rules for writing, reviewing, and maintaining requirements within the ACSS programme. All requirements authors — whether writing stakeholder needs, system requirements, or subsystem requirements — must apply these rules. The intent is to produce a requirements baseline that is unambiguous, verifiable, and traceable.

## 2. The SMART Requirements Rule

Every `shall` statement in this programme must be:

| Property | Definition | Test |
|---|---|---|
| **Specific** | Addresses exactly one condition or capability. | Can you split it into two independent requirements? If yes, do so. |
| **Measurable** | Contains a quantified threshold, enumeration, or defined binary condition. | Could a test engineer write a pass/fail criterion without asking the author? |
| **Achievable** | Technically and contractually within scope. | Has engineering reviewed it for feasibility? |
| **Relevant** | Traceable to a stakeholder need or derived necessity. | Does it have a valid PARENT or SOURCE field? |
| **Traceable** | Has a unique ID, a PARENT link, and a defined verification method. | Does the traceability script report it as covered? |

---

## 3. Mandatory Fields for Every Requirement

| Field | Description |
|---|---|
| `UID` | Unique identifier. Format: `{PREFIX}-{NNN}` (e.g., `SYS-007`). Never reuse a UID, even after deletion. |
| `TITLE` | Short noun phrase (≤ 10 words) describing the requirement subject. |
| `STATEMENT` | The `shall` statement. One sentence; one obligation. |
| `RATIONALE` | Why this requirement exists. Cite the driving concern. |
| `SOURCE` | The stakeholder(s) or standard that motivated this requirement. |
| `VERIFICATION` | Method code: `T` (Test), `A` (Analysis), `I` (Inspection), `D` (Demonstration). |
| `STATUS` | `Draft`, `Active`, `Deferred`, or `Deleted`. |
| `ALLOCATION` | The subsystem(s) or components responsible for implementing this requirement. |
| `PARENT` | UID of the parent requirement (mandatory for SYS and subsystem requirements). |

---

## 4. Language Rules

1. **Use "shall" for mandatory requirements.** Never use "will", "must", "should", or "may" in a `shall` statement. Reserve "should" for recommendations in design guidance documents only.
2. **One requirement, one obligation.** If a sentence contains the word "and" connecting two distinct obligations, it must be split.
3. **Define all terms.** Every technical term in a requirement must appear in the glossary before the requirement is baselined.
4. **Quantify performance.** Use numbers, tolerances, and units. "Fast", "sufficient", "adequate" are banned words in shall statements.
5. **Avoid implementation specification unless it is a genuine constraint.** A requirement states *what* the system shall do, not *how*.
6. **Use active voice.** "The system shall detect…" not "Obstacles shall be detected…"
7. **Avoid escape clauses.** Phrases such as "where practicable", "to the extent possible", and "as necessary" are banned unless a specific, verifiable criterion replaces the vague qualifier.

---

## 5. Bad-vs-Good Requirement Examples

The following eight examples illustrate common defects and their corrected forms. Each example uses the same ACSS domain.

---

### Example 1 — Ambiguous Performance Threshold

| | Requirement |
|---|---|
| **BAD** | The shuttle shall stop quickly when an obstacle is detected. |
| **Defect** | "Quickly" is not measurable. No pass/fail criterion can be written. |
| **GOOD** | The ACSS shall bring the vehicle to a complete stop within 5.0 metres when an obstacle is detected at or beyond 10 metres while travelling at maximum operational speed. |
| **Why better** | Quantified stopping distance, detection range, and speed condition. A test engineer can set up this scenario and measure the result. |

---

### Example 2 — Compound Requirement (Multiple Obligations)

| | Requirement |
|---|---|
| **BAD** | The system shall display real-time vehicle location on the passenger app and send push notifications for delays and allow passengers to report issues. |
| **Defect** | Three independent obligations in one sentence. Failure of one masks the status of the others in a verification matrix. |
| **GOOD (split into three)** | (a) The passenger mobile application shall display the real-time position of all active ACSS vehicles on a campus map, updated at intervals not exceeding 10 seconds. (b) The passenger mobile application shall issue a push notification to subscribed users when a vehicle is projected to arrive more than 3 minutes later than the published schedule. (c) The passenger mobile application shall provide a mechanism for passengers to submit service feedback within the application. |
| **Why better** | Each can be verified independently. Traceability links are clean. |

---

### Example 3 — Implementation Specification Masquerading as a Requirement

| | Requirement |
|---|---|
| **BAD** | The system shall use a Velodyne VLP-16 LiDAR sensor to detect obstacles. |
| **Defect** | Names a specific product. This is a design decision, not a requirement. Locks procurement unnecessarily. |
| **GOOD** | The ACSS shall incorporate a forward-facing LiDAR sensor capable of detecting a pedestrian-sized obstacle (0.5 m × 0.5 m cross-section) at a range of at least 30 metres in rain at visibility ≥ 50 metres. |
| **Why better** | States the capability; allows any sensor meeting the spec. Performance is verifiable through test. |

---

### Example 4 — Escape Clause

| | Requirement |
|---|---|
| **BAD** | The system shall, where practicable, provide an audio announcement at each stop. |
| **Defect** | "Where practicable" makes the requirement unverifiable. The implementer can always claim it was not practicable. |
| **GOOD** | The ACSS shall broadcast an audio announcement stating the stop name and next stop name upon arrival at every designated stop, at a minimum audible level of 65 dB(A) measured at 1 metre from any door opening. |
| **Why better** | Unambiguous obligation with a measurable acoustic threshold. |

---

### Example 5 — Negative Requirement (Prohibited Action)

| | Requirement |
|---|---|
| **BAD** | The system shall not store personally identifiable information. |
| **Defect** | Vague and difficult to verify exhaustively. Does not specify what data the system does collect or how it is handled. |
| **GOOD** | All passenger usage data collected by the ACSS shall be anonymised at the point of collection such that no individual passenger can be identified from any data record retained beyond the current journey. |
| **Why better** | States a positive design obligation (anonymise at collection), gives a time boundary (current journey), and is verifiable through data inspection. |

---

### Example 6 — Requirement Embedding a Rationale

| | Requirement |
|---|---|
| **BAD** | Because students with disabilities need equitable access to campus transport, the shuttle shall have a ramp. |
| **Defect** | Rationale belongs in the RATIONALE field, not in the statement. The "ramp" is also underspecified. |
| **GOOD** | **STATEMENT:** The ACSS vehicle shall deploy a boarding ramp or kneeling suspension that reduces the floor-to-kerb step height to ≤ 30 mm at all designated stops. **RATIONALE:** Passengers using manual or powered wheelchairs, and those with limited mobility, cannot board vehicles with a floor height exceeding 30 mm above kerb level without assistive intervention. |
| **Why better** | Statement and rationale are separated into their designated fields. Performance threshold is quantified. |

---

### Example 7 — Passive Voice with Unclear Subject

| | Requirement |
|---|---|
| **BAD** | In the event of a fault, a safe state shall be entered. |
| **Defect** | Who enters the safe state? The vehicle? The fleet management system? A person? The subject is ambiguous. |
| **GOOD** | Upon detection of any Category 1 fault (as defined in the ACSS Fault Classification Table), the vehicle autonomy stack shall autonomously transition the vehicle to the safe state within 3 seconds without requiring any operator intervention. |
| **Why better** | Clear subject (vehicle autonomy stack), clear trigger (Category 1 fault), quantified time constraint, and specified independence from operator action. |

---

### Example 8 — Untraceable Derived Requirement

| | Requirement |
|---|---|
| **BAD** | The communication link between the vehicle and ROC shall use AES-256 encryption. |
| **Defect** | Where did this come from? There is no parent link, no source, and no rationale. It reads like a design decision inserted as a requirement. |
| **GOOD** | **PARENT:** SYS-021 (Data Encryption in Transit) **STATEMENT:** All data transmitted between any ACSS vehicle and the Remote Operations Centre shall be encrypted using a symmetric cipher with an effective key length of at least 256 bits. **RATIONALE:** Derived from SYS-021 to protect passenger and operational data from interception on the shared campus network. The 256-bit minimum is derived from university IT security policy version 3.2. |
| **Why better** | Clear parent, traceable rationale, technology-neutral (does not mandate AES specifically), and cites the policy source. |

---

## 6. Review Checklist

Before submitting a requirements document for baseline approval, the author must confirm:

- [ ] Every UID is unique and follows the programme naming convention.
- [ ] No shall statement contains the words: quick, fast, sufficient, adequate, appropriate, reasonable, where practicable, to the extent possible.
- [ ] No shall statement contains more than one obligation (checked by "and" test).
- [ ] Every quantitative threshold has a unit.
- [ ] Every SYS requirement has a PARENT pointing to a valid SNE.
- [ ] Every subsystem requirement has a PARENT pointing to a valid SYS.
- [ ] Every requirement has a VERIFICATION method assigned.
- [ ] The traceability script runs with zero missing-link warnings for this requirement set.
