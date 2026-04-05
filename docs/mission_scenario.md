# Mission Scenario
## Autonomous Campus Shuttle System

**Document:** DOC-MISSION-001 | **Revision:** 1.0 | **Date:** 2026-04-05

---

## 1. Mission Overview

A university campus deploys **3 autonomous electric shuttles** on a fixed route
connecting the main campus entrance to the central library, with intermediate
stops at the student union, the science complex, and the athletics center.

The system must safely carry passengers from the main entrance to the library
and back, even under sensor degradation or obstacle detection events. The fleet
operates autonomously at SAE Level 4 autonomy (no human driver in the vehicle)
during normal service hours, supervised remotely by a single operator at the
Campus Mobility Operations Center.

---

## 2. Campus Environment Description

### 2.1 Route Geometry

```
[MAIN ENTRANCE] ──── 600 m ────> [STUDENT UNION] ──── 450 m ────>
    [SCIENCE COMPLEX] ──── 380 m ────> [ATHLETICS CENTER] ──── 520 m ────>
        [LIBRARY] ──────────── 1,550 m (return path) ───────────> [MAIN ENTRANCE]
```

- **Total loop distance:** Approximately 3.5 km per complete circuit
- **Lane width:** Shared 4-meter roadway with pedestrian crossings
- **Gradient:** Maximum 6% grade on the approach to the library hill
- **Surface:** Concrete and asphalt, well-maintained with painted lane markings
- **Speed zones:** 15 km/h through pedestrian crossings; 25 km/h on open segments

### 2.2 Environmental Challenges

| Challenge | Frequency | System Response Required |
|-----------|-----------|--------------------------|
| Pedestrian crossing at unmarked locations | Daily | Detection at >= 20 m; yield behavior |
| Cyclist overtaking or undercutting | Daily | Detection at >= 25 m; maintain separation |
| Delivery vehicles double-parked | Weekly | Re-route within lane or stop and wait |
| Campus event crowd overflow onto road | Monthly | Controlled stop; OC notification |
| GNSS signal blockage (building shadow zones) | Constant in 2 segments | LiDAR-SLAM localization |
| Rain / light precipitation | Seasonal | Sensor degradation handling; reduced speed |
| Fallen leaves obscuring lane markings | Seasonal | Map-based navigation; independent of markings |
| Night operation (18:00–22:00) | Daily | Camera IR and LiDAR; headlights |

---

## 3. Operational Scenarios

### 3.1 Scenario A — Normal Morning Commute

**Context:** Monday 08:15. Shuttle-01 departs the main entrance with 6 seated
passengers bound for the science complex. Conditions are clear and dry.

**Sequence of events:**

1. Shuttle-01 transitions from `Standby` to `Loading` at Main Entrance stop.
2. 6 passengers board over 2 minutes. Door interlock active; vehicle stationary.
3. OC issues departure authorization. Doors close, ramp stowed. Vehicle transitions to `InTransit`.
4. Vehicle accelerates to 20 km/h on open road segment.
5. Perception subsystem detects a cyclist at 28 m ahead; speed reduced to 15 km/h.
   Cyclist moves to cycle lane; vehicle resumes 20 km/h.
6. Vehicle approaches Student Union stop; no passengers request exit. Vehicle passes
   stop and continues per route plan.
7. Vehicle arrives at Science Complex stop; 4 passengers alight over 1.5 minutes.
   (`InTransit` → `Unloading` → `Loading` → `InTransit`)
8. Remaining 2 passengers continue to Athletics Center.
9. Full circuit completed in 14 minutes. Vehicle returns to Main Entrance stop.

**Key systems exercised:** SR-002 (speed limit), SR-003 (route adherence),
SR-014 (cyclist detection), SUB-006 (path planning), SUB-012 (door interlock).

---

### 3.2 Scenario B — Single Sensor Degradation

**Context:** Tuesday 14:30. Shuttle-02 is `InTransit` with 3 passengers.
Heavy rain reduces LiDAR unit 2 effective range from 60 m to 18 m.

**Sequence of events:**

1. Sensor Health Monitor detects LiDAR unit 2 range degradation. Status code 0x04
   (dirty lens / contamination) published to safety bus within 0.8 s of detection.
2. Safety Monitor transitions vehicle to `Degraded_Transit` mode.
   Speed limit reduced to 10 km/h via hardware-enforced speed limiter (SUB-011).
3. Alert transmitted to OC within 2.1 s of fault detection. OC operator acknowledged.
4. Navigation subsystem continues route with remaining 3 LiDAR units and full camera array.
5. Vehicle arrives at Athletics Center (next stop, 450 m ahead) at reduced speed.
   Unloading proceeds normally.
6. OC operator dispatches maintenance alert. Shuttle-02 directed to depot after current
   circuit. Shuttle-03 activated to provide coverage.
7. At depot, maintenance technician cleans LiDAR lens (< 10 minutes). Sensor health
   returns to nominal. OC issues authenticated reset; vehicle returns to `Standby`.

**Key systems exercised:** SR-010 (graceful degradation), SUB-004 (health monitoring),
SUB-011 (speed limiter in degraded mode), SR-017 (maintenance serviceability).

---

### 3.3 Scenario C — Unexpected Obstacle / Emergency Stop

**Context:** Wednesday 10:45. Shuttle-01 is `InTransit` at 22 km/h between the
Student Union and the Science Complex. A campus maintenance cart rolls out from a
service road 18 m ahead.

**Sequence of events:**

1. Perception subsystem fuses LiDAR and camera data; moving obstacle classified
   as "vehicle" at 18 m, crossing trajectory. TTC = 2.9 s.
2. Navigation path planner evaluates evasive maneuver; road width insufficient for
   lane change without entering opposing lane. Decision: emergency braking.
3. Drive-by-Wire receives emergency brake command. Brake ECU engages at maximum
   pressure (160 bar). Deceleration >= 5 m/s² achieved within 0.25 s of command.
4. Vehicle stops with 3.2 m clearance from the maintenance cart (within SR-001 5 m limit).
5. Safety Monitor transitions to `Emergency_Stop`. Hazard lights activate.
   OC alert transmitted within 1 s.
6. OC operator views live camera feed; confirms situation. Cart moves clear.
7. OC operator issues authenticated RESUME command. Shuttle-01 transitions back to
   `InTransit` and continues route at reduced speed of 15 km/h for next 200 m, then
   resumes 22 km/h.
8. Incident logged in tamper-evident event log with full sensor data preceding the stop.

**Key systems exercised:** SR-001 (collision avoidance), SUB-010 (emergency braking),
SR-012 (remote operator awareness), SR-020 (event logging), SUB-018 (hash chain integrity).

---

### 3.4 Scenario D — Remote Emergency Stop by Operator

**Context:** Thursday 16:00. OC operator observes on telemetry that Shuttle-03's
camera shows an undetected child running onto the route 15 m ahead (the child is
briefly occluded from the front LiDAR by a parked bicycle rack).

**Sequence of events:**

1. OC operator presses Emergency Stop on the remote console for Shuttle-03.
2. EMERGENCY_STOP command signed with operator's ECDSA P-256 certificate and
   transmitted via MQTT QoS-2 over TLS 1.3 to the vehicle.
3. Safety Monitor receives and authenticates command within 180 ms of transmission.
4. Emergency brake engaged; vehicle decelerates from 20 km/h to 0 within 3.8 s of
   command transmission (well within SR-012 5 s requirement).
5. Child clears the road. OC operator issues authenticated RESUME command.
6. Shuttle-03 resumes operation. Incident recorded in event log.

**Key systems exercised:** SR-012 (remote emergency stop), SR-008 (authentication),
SUB-015 (remote link security), SUB-016 (safety monitor watchdog), SUB-017 (state machine).

---

### 3.5 Scenario E — Campus Event Geofence Approach

**Context:** Friday 18:30. University football game ends. Crowd of several hundred
people spills onto the eastern segment of the shuttle route. The route segment is
temporarily outside the approved operating corridor due to an OC-issued route
modification that reduces the geofence boundary.

**Sequence of events:**

1. OC issues route modification, uploading updated geofence boundary to all vehicles.
2. Shuttle-02 is `InTransit` approaching the crowd-affected segment.
3. Navigation subsystem evaluates next waypoint: it is now outside the updated geofence.
4. Path planner rejects the route segment (SUB-008). Geofence boundary proximity
   detected at 12 m from limit; stop command issued.
5. Vehicle comes to a controlled stop at current position. OC notified.
6. Shuttle-02 transitions to `Standby` at temporary stop location.
7. OC re-routes Shuttle-02 to return to Main Entrance via reverse path.
   Shuttle-01 and Shuttle-03 held at Library and Athletics Center respectively until
   route is clear.
8. After 45 minutes, crowd clears. OC restores original geofence. Fleet resumes normal service.

**Key systems exercised:** SR-019 (geofence enforcement), SUB-008 (navigation geofence),
SR-009 (real-time information to OC), SR-012 (remote operations).

---

## 4. System Performance Targets

| Metric | Target | Basis |
|--------|--------|-------|
| Route cycle time (full loop, 3 passengers avg.) | 14–18 minutes | Route geometry + SR-002 |
| Fleet throughput (peak hour) | 48 passengers/hour | 3 vehicles × 3 trips/hr × avg 8 pax |
| Average wait time at any stop | < 8 minutes | Fleet headway |
| Operational availability | >= 95% (30-day average) | SR-004 |
| Energy consumption per loop | <= 2.1 kWh | Route length × average consumption |
| Daily operating range | >= 80 km per vehicle | SR-007 |
| Charging time (10% → 90% SOC) | <= 3 hours (DC fast charge) | Infrastructure spec |

---

## 5. Fleet Configuration

| Vehicle | Primary Route | Secondary | Notes |
|---------|---------------|-----------|-------|
| Shuttle-01 | Clockwise loop | Backup coverage | Primary fleet vehicle |
| Shuttle-02 | Clockwise loop | Clockwise loop | Primary fleet vehicle |
| Shuttle-03 | Counterclockwise | Emergency fill-in | Alternate direction for demand balancing |

All three vehicles are identical hardware configurations operating the same software
stack, enabling hot-spare substitution for any vehicle under maintenance.

---

## 6. Operations Center Functions

The Campus Mobility Operations Center (CMOC) is staffed during all shuttle
operating hours (06:00–22:00) with a minimum of one certified autonomous vehicle
supervisor. Key functions:

- **Real-time fleet monitoring:** Position, speed, mode, sensor health, battery SOC
  for all 3 vehicles simultaneously on a consolidated dashboard.
- **Remote command:** Issue emergency stop, route modification, mode change, and
  departure authorization for any vehicle.
- **Incident management:** Receive and acknowledge all vehicle alerts within 30 seconds.
- **Passenger communication:** Respond to intercom requests from any vehicle cabin
  within 60 seconds of activation.
- **Maintenance dispatch:** Coordinate maintenance technician response to sensor faults,
  mechanical issues, or post-incident inspections.
- **Performance reporting:** Generate daily, weekly, and monthly operational reports
  from vehicle telemetry data.

---

## 7. Key Safety Constraints

1. **No autonomous motion with open doors.** Hardware interlock prevents throttle
   release in any door-open state (SUB-012).

2. **All E-STOP events require operator reset.** No automatic recovery from Emergency_Stop
   state — human review required before resuming autonomous operation.

3. **Speed never exceeds 25 km/h** regardless of software commands (hardware enforced,
   SR-002, SUB-011).

4. **Single sensor fault reduces speed to 10 km/h** automatically (SR-010).

5. **Dual sensor fault triggers controlled stop** — the system does not attempt to
   continue with two or more sensors failed (SR-011).

6. **Geofence is absolute** — no software override can command motion outside the
   approved campus boundary (SR-019).

7. **All external commands must be cryptographically signed** — unsigned or
   improperly authenticated commands are rejected and logged (SR-008).
