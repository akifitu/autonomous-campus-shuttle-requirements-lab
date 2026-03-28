# Test Cases — Autonomous Campus Shuttle System

## Format

Each test case record contains:
- **UID:** Unique identifier (TC-NNN)
- **Title:** Short noun phrase
- **Requirement(s) Verified:** UIDs of requirements this test addresses
- **Verification Level:** From verification-strategy.md
- **Method:** T / D / I / A
- **Preconditions:** System state and environmental conditions required before the test begins
- **Test Procedure:** Step-by-step actions
- **Expected Result:** The observable outcome that constitutes a pass
- **Pass Criterion:** The quantitative or binary condition that must be met
- **Status:** Planned / In Progress / Passed / Failed

---

## TC-001 — Maximum Speed Enforcement

**UID:** TC-001
**Title:** Maximum Operational Speed Enforcement
**Requirements Verified:** SYS-001, NAV-003
**Verification Level:** System Integration Test
**Method:** T
**Preconditions:**
- Vehicle fully commissioned and autonomy stack operational.
- Route configuration loaded with 25 km/h speed limit on all segments.
- Test track on private road with clear sightlines; no pedestrians or obstacles.
- Calibrated GPS data logger connected (sampling rate ≥ 10 Hz).

**Test Procedure:**
1. Set vehicle to autonomous mode on a 300 m straight test segment.
2. Command vehicle to travel the full length of the segment at the maximum planned speed.
3. Record GPS speed data continuously throughout the run.
4. Repeat for three consecutive runs.
5. Extract peak speed from each run.
6. Repeat the above procedure with a software fault injected that commands 30 km/h target speed; confirm the hard cut-off engages.

**Expected Result:** The vehicle's GPS-measured speed does not exceed 25.5 km/h in normal operation (allowing 0.5 km/h measurement tolerance). When 30 km/h is commanded, the vehicle speed is capped at 27 km/h by the hard cut-off in NAV-003.

**Pass Criterion:** Peak measured speed ≤ 25.5 km/h across all three normal-operation runs. Hard cut-off engages at ≤ 27 km/h in fault-injection run.

**Status:** Planned

---

## TC-002 — Vehicle Positioning Accuracy

**UID:** TC-002
**Title:** GNSS/INS Fusion Positioning Accuracy
**Requirements Verified:** SYS-002, NAV-001
**Verification Level:** System Integration Test
**Method:** T
**Preconditions:**
- RTK-GNSS reference system set up at test site; absolute accuracy < 0.05 m.
- Vehicle positioned at start of a 500 m test corridor.
- Clear sky view for GNSS; no artificial signal attenuation.

**Test Procedure:**
1. Enable vehicle positioning system.
2. Drive vehicle (in manual mode to isolate positioning from navigation) along the 500 m corridor.
3. Record vehicle-reported position and RTK reference position at 1 Hz.
4. Compute the RMS error between reported and reference positions over all samples.
5. Repeat the run with a GNSS signal blocker applied for 30 seconds at the corridor midpoint; confirm position estimate remains within tolerance during the outage period using INS dead-reckoning (NAV-001 test).

**Expected Result:** RMS position error ≤ 0.5 m under normal GNSS conditions. During the 30-second GNSS outage, position error does not exceed 0.5 m RMS computed over the outage period.

**Pass Criterion:** RMS error ≤ 0.5 m in both conditions.

**Status:** Planned

---

## TC-003 — Maximum Stopping Distance

**UID:** TC-003
**Title:** Emergency Stopping Distance at Maximum Speed
**Requirements Verified:** SYS-003, SAF-001
**Verification Level:** System Integration Test
**Method:** T
**Preconditions:**
- Vehicle travelling autonomously at 25 km/h on a straight test segment (dry surface).
- Calibrated stationary obstacle target (0.5 m × 0.5 m, retroreflective) placed at 10 m ahead of the vehicle's position when the detection trigger is expected.
- High-speed data logger recording vehicle speed, braking command, and distance at 100 Hz.
- Distance markers painted on test surface at 1 m intervals.

**Test Procedure:**
1. Start vehicle from 50 m before the obstacle; allow it to reach 25 km/h.
2. Verify vehicle detects obstacle at ≥ 10 m range (logged LiDAR return).
3. Allow the vehicle's autonomous system to apply braking.
4. Record the stopping point on the distance markers.
5. Measure the distance from the obstacle's front face to the vehicle's front bumper at standstill.
6. Repeat three times on a dry surface and twice on a wet surface (simulated by water spray to achieve ISO 15037-1 defined wet friction surface).

**Expected Result:** Vehicle comes to a complete stop (speed = 0, confirmed by data logger) with a gap of at least 0 m to the obstacle (contact not permitted). Total stopping distance from detection point ≤ 5.0 m.

**Pass Criterion:** Stopping distance ≤ 5.0 m in all five runs. No contact with obstacle in any run.

**Status:** Planned

---

## TC-004 — Schedule Adherence Measurement

**UID:** TC-004
**Title:** 30-Day Schedule Adherence Campaign
**Requirements Verified:** SYS-004
**Verification Level:** Operational Acceptance Test
**Method:** A
**Preconditions:**
- Vehicle in revenue service on North-Central route.
- Published timetable available in the fleet management system.
- Automated stop arrival logging active (timestamps recorded against schedule).

**Test Procedure:**
1. Extract stop arrival timestamps for all scheduled stops over a 30-day operating period.
2. Compare each recorded arrival time against the published scheduled arrival time.
3. Classify each arrival as "on time" (within ±2 min), "early" (> 2 min early), or "late" (> 2 min late).
4. Calculate the punctuality percentage: (on-time arrivals / total scheduled arrivals) × 100%.
5. Produce a trend chart and a per-route breakdown.

**Expected Result:** At least 92% of all stop arrivals fall within the ±2-minute window.

**Pass Criterion:** Punctuality ≥ 92% over the 30-day measurement period.

**Status:** Planned

---

## TC-005 — Emergency Stop Demonstration

**UID:** TC-005
**Title:** Passenger Emergency Stop Button — End-to-End Demonstration
**Requirements Verified:** SYS-006, SAF-001
**Verification Level:** Subsystem Integration Test
**Method:** D (with timing measurement)
**Preconditions:**
- Vehicle stationary on a private test area; no passengers other than test operators.
- Data logger attached to door state, propulsion state, and hazard light state.
- Stopwatch and independent observer present.

**Test Procedure:**
1. Start vehicle moving at 10 km/h in autonomous mode on a straight segment.
2. Test operator activates the front emergency stop button.
3. Record time from button press to: (a) braking command issued, (b) vehicle at zero speed, (c) doors open, (d) hazard lights active.
4. Confirm all four safe-state conditions are met within 10 seconds of button press.
5. Repeat with the rear emergency stop button.
6. Repeat both with a remote ROC stop command.

**Expected Result:** All four safe-state conditions achieved within 10 seconds of activation in all six test runs. Braking command issued within 500 ms of activation (SAF-001 confirmation).

**Pass Criterion:** Safe state achieved ≤ 10 s in all runs. Brake actuation ≤ 500 ms in all runs.

**Status:** Planned

---

## TC-006 — LiDAR Obstacle Detection Range

**UID:** TC-006
**Title:** Obstacle Detection Range — Dry and Rain Conditions
**Requirements Verified:** SYS-007, SAF-002
**Verification Level:** Subsystem Integration Test
**Method:** T
**Preconditions:**
- Vehicle stationary on private test site.
- Calibrated obstacle targets: cylindrical foam column 0.5 m diameter, 1.7 m height, positioned at measured ranges of 10, 20, 30, and 35 m ahead of the vehicle.
- Rain simulation rig producing 15 mm/hour rainfall (below the SYS-009 minimum) in the dry condition; 25 mm/hour in the rain condition.

**Test Procedure:**
1. Enable SAF perception module; begin logging detection events.
2. Place obstacle at 35 m; confirm detection event is logged.
3. Place obstacle at 30 m; confirm detection event is logged.
4. Place obstacle at 20 m under rain simulation; confirm detection event is logged.
5. Vary obstacle angle and partial occlusion; record minimum detection range across all configurations.
6. Run classification accuracy test: present 50 randomised obstacle presentations (pedestrian, cyclist, vehicle, static obstacle); record classification output vs. ground truth.

**Expected Result:** Obstacle detected at ≥ 30 m in dry conditions; ≥ 20 m in rain. Classification accuracy ≥ 90% in dry, ≥ 80% in rain.

**Pass Criterion:** Detection at stated ranges achieved in all runs. Classification accuracy meets thresholds over 50-presentation sample.

**Status:** Planned

---

## TC-007 — Pedestrian Right-of-Way Response

**UID:** TC-007
**Title:** Pedestrian Incursion Detection and Stop
**Requirements Verified:** SYS-008, NAV-002
**Verification Level:** System Integration Test
**Method:** T
**Preconditions:**
- Vehicle travelling autonomously at 20 km/h on straight test segment.
- Pedestrian simulator: a standardised crash test dummy mounted on a wheeled cart, radio-controlled, crossing perpendicular to the vehicle path at 1 m/s.
- Distance to crossing point: 15 m from vehicle when dummy is released.
- Video recording from overhead and side camera for evidence.

**Test Procedure:**
1. Start vehicle at 20 km/h toward the crossing point.
2. Release dummy cart to cross the vehicle's path when vehicle is 15 m from the crossing point.
3. Record: detection range, time from detection to braking command, vehicle speed at crossing point, and whether the vehicle stops before reaching the dummy's last position.
4. Repeat 10 times.
5. Repeat with dummy crossing at 2 m/s to test higher-speed incursion.

**Expected Result:** Vehicle detects dummy at ≥ 15 m and decelerates to zero before reaching the dummy's last recorded position in all 10 runs.

**Pass Criterion:** Zero contact events in all 10 runs at each crossing speed. Vehicle stopped before dummy's last position in all runs.

**Status:** Planned

---

## TC-008 — Weather Operating Envelope

**UID:** TC-008
**Title:** Rain and Temperature Operating Limit Verification
**Requirements Verified:** SYS-009
**Verification Level:** System Integration Test
**Method:** T
**Preconditions:**
- Indoor sensor rig capable of simulating 25 mm/hour rainfall at -5°C and +40°C.
- All SAF and NAV sensors mounted on test rig.
- Obstacle target placed at 20 m within the rig.

**Test Procedure:**
1. Set rain rate to 25 mm/hour and temperature to +20°C (baseline condition); confirm obstacle detected at ≥ 20 m.
2. Reduce temperature to -5°C; repeat obstacle detection test; confirm sensor functions within specification.
3. Increase temperature to +40°C; repeat obstacle detection test.
4. Increase rain rate to 30 mm/hour (above operating envelope); confirm system generates an operational suspension alert to the ROC within 60 seconds.

**Expected Result:** Sensor functions meet spec at -5°C to +40°C with 25 mm/hour rain. System generates alert and suspends service when rain rate exceeds 25 mm/hour.

**Pass Criterion:** Obstacle detected at ≥ 20 m at all temperatures within envelope. Suspension alert generated within 60 s of envelope exceedance.

**Status:** Planned

---

## TC-009 — Automatic Safe-State on Category 1 Fault

**UID:** TC-009
**Title:** Safe-State Entry on Fault Injection
**Requirements Verified:** SYS-010, SAF-003
**Verification Level:** Subsystem Integration Test
**Method:** T
**Preconditions:**
- Vehicle on private test area at 10 km/h.
- Fault injection harness connected to autonomy stack.
- Data logger recording all system state transitions at 100 Hz.

**Test Procedure:**
1. Inject Category 1 fault: primary LiDAR total failure.
2. Measure time from fault detection event to safe-state completion (propulsion off, doors open, hazard lights on).
3. Confirm transition completed within 3 seconds.
4. Repeat with Category 1 fault: autonomy stack process crash.
5. Repeat with Category 1 fault: uncontrolled acceleration command (>27 km/h target injected).
6. Reset and restore normal operation between each test.

**Expected Result:** Safe state achieved within 3 seconds for all three fault types without requiring operator intervention.

**Pass Criterion:** Safe-state transition ≤ 3 s in all three fault scenarios. No operator input required.

**Status:** Planned

---

## TC-010 — Watchdog Timer Test

**UID:** TC-010
**Title:** Hardware Watchdog Timer Activation
**Requirements Verified:** SAF-004
**Verification Level:** Subsystem Component Test
**Method:** T
**Preconditions:**
- Autonomy stack running in hardware-in-the-loop test environment.
- Oscilloscope connected to watchdog output pin.
- Data logger recording keep-alive signal and watchdog reset output.

**Test Procedure:**
1. Confirm normal operation: keep-alive signal issued every 450 ms; watchdog does not trigger.
2. Suspend the keep-alive signal by halting the software thread that generates it.
3. Measure time from last keep-alive to watchdog trigger output.
4. Confirm watchdog output signal is generated within 500 ms of last keep-alive.
5. Confirm the watchdog trigger causes a safe-state command to be issued to the vehicle motion controller.
6. Restore keep-alive signal and confirm system returns to normal operation.

**Expected Result:** Watchdog triggers within 500 ms of keep-alive timeout. Safe-state command issued.

**Pass Criterion:** Watchdog trigger ≤ 500 ms from last keep-alive. Safe-state command confirmed by data logger.

**Status:** Planned

---

## TC-011 — Wheelchair Boarding Ramp Deployment

**UID:** TC-011
**Title:** Boarding Ramp Deployment Time and Step Height
**Requirements Verified:** SYS-011, PIF-001
**Verification Level:** Subsystem Integration Test
**Method:** D (with measurement)
**Preconditions:**
- Vehicle stationary at a designated stop with nominal kerb height (150 mm above road surface, as per stop design specification).
- Calibrated step-height measurement gauge (resolution 1 mm).
- Stopwatch.

**Test Procedure:**
1. Vehicle comes to a complete stop at the designated stop position.
2. Start timer at vehicle standstill.
3. Observe ramp/kneeling activation sequence.
4. Stop timer when ramp/kneeling reaches deployed position.
5. Measure step height between vehicle floor and kerb surface with calibrated gauge.
6. Confirm ramp retracts automatically before vehicle moves (verify by commanding departure without manual retraction).
7. Repeat at all four designated stops to account for variations in kerb height.

**Expected Result:** Ramp deployed within 15 seconds of vehicle standstill; step height ≤ 30 mm at all stops; ramp retracts before departure in all cases.

**Pass Criterion:** Deployment time ≤ 15 s at all four stops. Step height ≤ 30 mm at all four stops. No departure with ramp extended.

**Status:** Planned

---

## TC-012 — Audio Announcement Sound Level

**UID:** TC-012
**Title:** Stop Announcement Sound Pressure Level
**Requirements Verified:** SYS-012, PIF-002
**Verification Level:** Subsystem Integration Test
**Method:** T
**Preconditions:**
- Vehicle stationary at simulated stop (ambient noise ≤ 50 dB(A)).
- Class 1 integrating sound level meter (IEC 61672), calibrated within 12 months.
- Meter positioned at 1 m from each door opening at ear height (1.5 m).

**Test Procedure:**
1. Trigger arrival announcement for Stop 1 (North Campus).
2. Record equivalent continuous sound level (LAeq) for the duration of the announcement.
3. Repeat at each door opening.
4. Verify that announcement content includes current stop name and next stop name.
5. Repeat measurement under simulated outdoor ambient noise of 60 dB(A).

**Expected Result:** LAeq ≥ 65 dB(A) at 1 m from each door opening in both ambient conditions. Announcement content includes current and next stop name.

**Pass Criterion:** LAeq ≥ 65 dB(A) at all measurement positions. Content check: pass.

**Status:** Planned

---

## TC-013 — ETA Display Accuracy at Stops

**UID:** TC-013
**Title:** Estimated Time of Arrival Display Accuracy
**Requirements Verified:** SYS-013
**Verification Level:** System Integration Test
**Method:** T
**Preconditions:**
- Vehicle in revenue service on North-Central route.
- Observer stationed at North Campus stop with stopwatch.
- ETA display at stop operational.

**Test Procedure:**
1. Record the ETA displayed on the stop display at T-0 (time of reading).
2. Record the actual vehicle arrival time.
3. Compute ETA error = actual arrival − displayed ETA at T-0.
4. Repeat for 50 consecutive vehicle arrivals across peak and off-peak periods.
5. Calculate the percentage of readings with |ETA error| ≤ 60 seconds.

**Expected Result:** At least 90% of 50 ETA readings are within ±1 minute of actual arrival.

**Pass Criterion:** ≥ 45 of 50 readings (90%) with error ≤ 60 s.

**Status:** Planned

---

## TC-014 — Passenger Counting Accuracy

**UID:** TC-014
**Title:** Passenger Counter Accuracy Over Boarding Cycles
**Requirements Verified:** SYS-015, PIF-003
**Verification Level:** Subsystem Integration Test
**Method:** T
**Preconditions:**
- Vehicle stationary at test stop.
- Test team of known size (10 persons) to perform controlled boarding cycles.
- Fleet management dashboard displaying real-time occupancy count.
- Video recording of boarding events for post-test reconciliation.

**Test Procedure:**
1. Confirm vehicle shows 0 occupancy at start.
2. Board all 10 persons one at a time; record dashboard occupancy after each boarding.
3. Alight all 10 persons one at a time; record dashboard occupancy after each alighting.
4. Repeat the full cycle 5 times.
5. After each cycle, compare the final dashboard occupancy (should be 0) against the ground truth (0).
6. Record the maximum deviation observed during any cycle.

**Expected Result:** Dashboard occupancy after each complete cycle returns to 0. Maximum deviation at any point during any cycle is ≤ 1 passenger.

**Pass Criterion:** End-of-cycle occupancy = 0 in all 5 cycles. Maximum mid-cycle deviation ≤ 1.

**Status:** Planned

---

## TC-015 — Fleet Dashboard Latency

**UID:** TC-015
**Title:** ROC Dashboard Data Latency
**Requirements Verified:** SYS-016, FLT-004
**Verification Level:** System Integration Test
**Method:** T
**Preconditions:**
- Vehicle in operation on campus route.
- ROC dashboard active on test workstation.
- External GPS data logger on vehicle (independent reference, 1 Hz).
- Network time protocol (NTP) synchronised clocks on vehicle and ROC server.

**Test Procedure:**
1. Record vehicle GPS position and timestamp from the independent data logger.
2. Record the timestamp at which the same position appears on the ROC dashboard.
3. Compute latency = ROC display timestamp − vehicle GPS timestamp.
4. Repeat 100 times over a 15-minute period including the vehicle stopping and moving.
5. Calculate mean latency, 95th percentile latency, and maximum latency.

**Expected Result:** Dashboard data latency ≤ 5 seconds for all 100 measurements.

**Pass Criterion:** Maximum latency ≤ 5 s. 95th percentile ≤ 3 s.

**Status:** Planned
