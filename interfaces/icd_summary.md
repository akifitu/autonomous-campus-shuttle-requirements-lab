# Interface Control Document Summary
## Autonomous Campus Shuttle System — ICD-001 Rev 1.0

**Project:** Autonomous Campus Shuttle System
**Document ID:** ICD-SUM-001
**Date:** 2026-04-05
**Status:** Approved

---

## Interface Overview

The Autonomous Campus Shuttle System exposes four primary interfaces that cross
subsystem boundaries. Each interface is formally defined in
`interfaces/interface_definitions.yaml`.

| ICD ID  | Interface Name                  | Provider                  | Consumer                        | Type          |
|---------|---------------------------------|---------------------------|---------------------------------|---------------|
| ICD-001 | LiDAR Sensor Interface          | LiDAR Hardware            | Perception Fusion Processor     | Data/Electrical|
| ICD-002 | CAN Bus Vehicle Interface       | Drive-by-Wire ECU         | Chassis Actuators / Body ECUs   | Data/Control  |
| ICD-003 | V2X Communication Interface     | V2X Subsystem             | RSUs / Remote Ops / Other OBUs  | Wireless Data |
| ICD-004 | Passenger HMI Interface         | Passenger Management Sub  | Passengers                      | Human/Data    |

---

## ICD-001: LiDAR Sensor Interface

**Purpose:** Carries raw 3D point cloud data from each LiDAR unit to the sensor
fusion processor within the Perception subsystem.

**Key Parameters:**

- Protocol: UDP/IP over 100BASE-TX Ethernet
- Data Rate: ~18 Mbit/s per sensor unit (1206-byte packets at 1876 Hz)
- Scan Rate: 10 Hz (360-degree full scan)
- Range Resolution: ±0.02 m at 20 m
- Synchronization: GPS PPS signal, ±1 µs accuracy
- Fault Signaling: Status byte in packet header with 5 fault codes

**Critical Design Notes:**

- All LiDAR units must share a common PPS time reference to enable temporal
  alignment of multi-unit point clouds for fusion.
- The IP67 rating on connectors is mandatory given the outdoor mounting
  environment and campus weather exposure.
- Lens contamination alerts (fault code 0x04) must be surfaced to the remote
  operations center as a maintenance advisory within 60 seconds.

---

## ICD-002: CAN Bus Vehicle Interface

**Purpose:** Carries control commands from the Drive-by-Wire ECU to chassis
actuators (steering, braking, throttle) and status feedback from the chassis
and body systems back to Drive-by-Wire.

**Key Parameters:**

- Protocol: ISO 11898-2 High-Speed CAN at 500 kbit/s
- Frame Format: CAN 2.0B (29-bit extended identifier)
- Critical Messages: DBW_SteeringCommand (20 ms), DBW_BrakeCommand (10 ms),
  DBW_ThrottleCommand (20 ms)
- Bus Load: 70% nominal, 85% peak
- Door Interlock: BODY_DoorStatus.interlock_active bit inhibits throttle release

**Critical Design Notes:**

- The `emergency_brake` bit in DBW_BrakeCommand must be implemented as a
  fail-safe: the brake ECU shall engage maximum braking if the message timeout
  expires without a refresh, regardless of the bit value in the last received
  message.
- The `interlock_active` bit in BODY_DoorStatus is the hardware safety
  interlock for door-motion prevention (SUB-012). This signal is the authoritative
  interlock source; software-only interlocks are insufficient.
- CAN bus termination resistors must be confirmed during vehicle integration
  testing; improper termination causes reflection-induced bit errors at high
  bus load.

---

## ICD-003: V2X Communication Interface

**Purpose:** Supports vehicle-to-everything communication including:
- Safety message broadcast to other vehicles and RSUs (DSRC/C-V2X)
- Traffic signal phase information reception
- Remote operations center telemetry and command link (MQTT/TLS)

**Key Parameters:**

- DSRC: IEEE 802.11p at 5.9 GHz, 23 dBm EIRP, 300 m typical range
- C-V2X: 3GPP Rel-14 PC5, automatic fallback from DSRC (SUB-014)
- BSM Broadcast Rate: 10 Hz per SAE J2735
- Ops Center Link: MQTT QoS-2 over TLS 1.3, port 8883
- Command Authentication: ECDSA P-256 per message, University CA certificates
- CRL Check Interval: Every 6 hours (SR-008, SUB-015)

**Critical Design Notes:**

- The dual-mode DSRC/C-V2X fallback (SUB-014) must achieve switchover within
  2 seconds without loss of the remote operations command channel.
- All telemetry published to `shuttle/{vehicle_id}/telemetry` must include a
  monotonically increasing sequence number to enable the operations center to
  detect dropped messages.
- BSM pseudonym certificate rotation must not cause a gap in transmission
  exceeding 100 ms; certificate pre-loading is required.

---

## ICD-004: Passenger HMI Interface

**Purpose:** Provides passengers with real-time route and vehicle status
information, and enables emergency communication with the remote operations
center.

**Key Parameters:**

- Display: 10.1-inch touchscreen, 600 cd/m² minimum (sunlight readable)
- Languages: English, Spanish, Mandarin
- Accessibility: WCAG 2.1 Level AA, Bluetooth HFP for screen reader
- Audio: 75 dB(A) minimum at 1 m in 70 dB(A) ambient noise
- Intercom: Full-duplex G.711, activated within 3 s (SR-018)
- Emergency Button: Red, 40 mm, one per seating zone, Braille labeled

**Critical Design Notes:**

- The emergency button must connect to the remote operations center independently
  of the main vehicle network. A dedicated cellular backup path is recommended
  to ensure intercom availability during any V2X subsystem fault.
- ETA display must update at the same 5-second interval required by SR-009.
  Stale ETA displays (older than 10 seconds) must be visually indicated to
  passengers.
- All HMI elements within passenger reach must comply with ADA 309.4 (no tight
  grasping or twisting) — lever-style activators are preferred over twist-locks.

---

## Interface Dependency Matrix

| Interface | Depends On | Required For |
|-----------|-----------|--------------|
| ICD-001 (LiDAR) | Vehicle power distribution (12V) | SUB-001, SUB-003, SUB-004 |
| ICD-002 (CAN Bus) | Vehicle chassis hardware | SUB-009, SUB-010, SUB-011, SUB-012 |
| ICD-003 (V2X) | Campus network / LTE coverage | SR-008, SR-009, SR-012, SR-016, SR-018 |
| ICD-004 (HMI) | ICD-003 (ops center link for intercom) | SR-007, SR-018, SUB-013 |

---

## Open Interface Issues

| Issue ID | Description | Owner | Target Resolution |
|----------|-------------|-------|-------------------|
| II-001 | DSRC channel overlap with campus Wi-Fi on 5.9 GHz band requires RF coexistence study | V2X Team | Rev 1.1 |
| II-002 | CAN bus load budget does not include safety monitor monitoring messages; budget must be updated | DBW Team | Rev 1.1 |
| II-003 | Passenger HMI Mandarin TTS voice quality not yet validated with native speaker panel | HMI Team | Prototype phase |
