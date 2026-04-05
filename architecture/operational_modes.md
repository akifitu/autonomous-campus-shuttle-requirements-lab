# Operational Modes — State Machine
## Autonomous Campus Shuttle System

**Document:** ARCH-OPS-001 | **Revision:** 1.0 | **Date:** 2026-04-05

This document defines the operational mode state machine for the Autonomous
Campus Shuttle System. The state machine is implemented in the Safety Monitor
subsystem (SUB-017) and governs which vehicle actions and subsystem behaviors
are permitted in each mode.

---

## State Machine Diagram

```mermaid
stateDiagram-v2
    [*] --> PowerOff : Vehicle powered down

    PowerOff --> Initialization : Ignition ON / Power applied
    note right of PowerOff
        All actuators unpowered.
        Event log persists on NVMe.
        Scheduled charging may occur.
    end note

    Initialization --> Standby : Self-test PASS\n(all subsystems healthy)
    Initialization --> Maintenance : Self-test FAIL\n(non-critical fault detected)
    Initialization --> PowerOff : Self-test FAIL\n(critical fault — safe shutdown)
    note right of Initialization
        Duration: ≤ 90 seconds.
        Checks: sensor connectivity,
        map currency, CAN bus,
        V2X link, battery SOC ≥ 20%.
    end note

    Standby --> Loading : Mission assigned by OC\n+ vehicle at designated stop\n+ all systems nominal
    Standby --> Maintenance : Maintenance request\n(authenticated OC command)
    Standby --> PowerOff : Scheduled shutdown\nOR battery SOC < 10%
    note right of Standby
        Vehicle stationary.
        Sensors active (idle scan).
        V2X link maintained.
        Doors locked.
        Speed = 0 km/h (enforced).
    end note

    Loading --> InTransit : Doors CLOSED + Locked\n+ Ramp STOWED\n+ Passenger count confirmed\n+ OC departure authorization
    Loading --> Standby : Mission cancelled\n(OC command) OR\ntimeout (> 5 min with no departure)
    Loading --> Emergency_Stop : Emergency button pressed\nOR safety fault detected
    note right of Loading
        Doors OPEN (boarding allowed).
        Vehicle STATIONARY (hardware interlock).
        Occupancy sensing active.
        Boarding audio announcements.
        Max wait: 5 minutes.
    end note

    InTransit --> Unloading : Arrival at next stop\n(within 2 m of stop coordinates)
    InTransit --> Emergency_Stop : Collision imminent\nOR dual sensor failure\nOR geofence violation\nOR remote E-STOP command\nOR passenger emergency button
    InTransit --> Degraded_Transit : Single sensor failure\n(speed reduced to 10 km/h)
    note right of InTransit
        Autonomous navigation active.
        Max speed: 25 km/h.
        Continuous obstacle detection.
        BSM broadcasting at 10 Hz.
        Telemetry to OC at 1 Hz.
    end note

    Degraded_Transit --> InTransit : Sensor fault cleared\n(OC authorization required)
    Degraded_Transit --> Emergency_Stop : Second sensor failure\nOR remote E-STOP\nOR OC override
    Degraded_Transit --> Unloading : Arrival at stop\n(proceed to unload passengers)
    note right of Degraded_Transit
        Single sensor failed.
        Max speed: 10 km/h.
        Fault notification sent to OC.
        OC monitoring required.
        Route continues to next stop.
    end note

    Unloading --> Loading : Unloading complete\n(occupancy delta confirmed)\n+ next mission assigned
    Unloading --> Standby : All passengers alighted\n+ no next mission\n+ return to depot
    Unloading --> Emergency_Stop : Safety fault OR\npassenger emergency
    note right of Unloading
        Doors OPEN (alighting allowed).
        Vehicle STATIONARY (hardware interlock).
        Departure announcements queued.
        Max dwell: 3 minutes.
    end note

    Emergency_Stop --> Maintenance : Fault cleared + authenticated\nOC reset command issued\n+ safety officer sign-off
    Emergency_Stop --> PowerOff : Extended E-STOP (> 30 min)\nOR battery critical
    note right of Emergency_Stop
        Vehicle halted (brakes engaged).
        Hazard lights ACTIVE (1 Hz flash).
        All doors unlocked for evacuation.
        Intercom to OC MANDATORY.
        Motion INHIBITED (hardware).
        BSM emergency flag SET.
    end note

    Maintenance --> Standby : Maintenance complete\n+ all systems nominal\n+ OC authorization
    Maintenance --> PowerOff : Maintenance requires power-off
    note right of Maintenance
        Autonomous motion DISABLED.
        Manual/slow-speed move permitted
        (< 5 km/h, OC supervision).
        Diagnostic interface ACTIVE.
        Sensor calibration allowed.
        Doors may be opened freely.
    end note

    PowerOff --> [*]
```

---

## State Definitions

| State | Motion Permitted | Doors | Max Speed | V2X Active | Sensors |
|-------|-----------------|-------|-----------|-----------|---------|
| PowerOff | No | Locked | 0 | No | Off |
| Initialization | No | Locked | 0 | Partial | Starting |
| Standby | No | Locked | 0 | Yes | Active (idle) |
| Loading | No | Open | 0 (HW lock) | Yes | Active |
| InTransit | Yes (autonomous) | Locked | 25 km/h | Yes | Active |
| Degraded_Transit | Yes (autonomous) | Locked | 10 km/h | Yes | Partial |
| Unloading | No | Open | 0 (HW lock) | Yes | Active |
| Emergency_Stop | No | Unlocked | 0 (HW lock) | Yes (alert) | Active |
| Maintenance | Limited (< 5 km/h, manual) | Free | 5 km/h | Optional | Configurable |

---

## Transition Trigger Definitions

| Trigger | Source | Description |
|---------|--------|-------------|
| `MISSION_ASSIGNED` | Operations Center | OC dispatches shuttle to serve a stop request |
| `DOORS_CLOSED_LOCKED` | Passenger Management / HW | Hardware confirms all doors are secured |
| `RAMP_STOWED` | Passenger Management | Ramp deployment sensor confirms stowed position |
| `DEPARTURE_AUTH` | Operations Center | OC issues go-ahead for departure |
| `ARRIVAL_AT_STOP` | Navigation | Vehicle within 2 m of stop coordinates |
| `COLLISION_IMMINENT` | Perception / Safety Monitor | TTC < 1.0 s to any obstacle |
| `DUAL_SENSOR_FAILURE` | Perception | Health monitor reports ≥ 2 simultaneous sensor faults |
| `SINGLE_SENSOR_FAILURE` | Perception | Health monitor reports exactly 1 sensor fault |
| `SENSOR_FAULT_CLEARED` | Perception | Previously faulted sensor returns to nominal |
| `GEOFENCE_VIOLATION` | Navigation | Position estimate within 5 m of geofence with no approved route |
| `REMOTE_ESTOP` | Operations Center (V2X) | Authenticated EMERGENCY_STOP command received |
| `PASSENGER_EMERGENCY` | Passenger Management | Emergency button pressed in cabin |
| `MAINTENANCE_REQUEST` | Operations Center | Authenticated SET_MODE:MAINTENANCE command |
| `FAULT_CLEARED_OC_RESET` | Safety Monitor + OC | All active faults cleared AND OC issues authenticated reset |
| `SELF_TEST_PASS` | Safety Monitor | All initialization checks pass within thresholds |
| `SELF_TEST_FAIL_CRITICAL` | Safety Monitor | Critical fault detected (e.g., brake ECU failure) |
| `SELF_TEST_FAIL_NONCRITICAL` | Safety Monitor | Non-critical fault (e.g., one camera offline) |
| `SCHEDULED_SHUTDOWN` | Operations Center | Planned end-of-service command |
| `BATTERY_CRITICAL` | Drive-by-Wire / BMS | Battery SOC falls below 10% |
| `MAINTENANCE_COMPLETE` | Maintenance Technician | Technician confirms all maintenance tasks complete via diagnostic interface |

---

## Safety Invariants

The following conditions must hold true in all states where they are applicable.
The Safety Monitor subsystem enforces these as hardware or software-level constraints:

1. **Speed Invariant:** Vehicle longitudinal speed shall be 0 km/h when `interlock_active = 1`
   (doors or ramp not fully closed/stowed). This is enforced by hardware interlock (SUB-012).

2. **Motion Inhibit in Emergency_Stop:** Once Emergency_Stop is entered, the hardware
   watchdog and emergency controller shall hold brakes engaged until an authenticated
   OC reset command is received. Software alone cannot release this state.

3. **E-STOP Completeness:** Emergency_Stop is reachable from every operational state
   (InTransit, Degraded_Transit, Loading, Unloading) via safety fault triggers.

4. **Geofence Absolute:** The Geofence_Violation trigger shall cause Emergency_Stop
   regardless of current operational state, with no override available below
   Emergency_Stop level.

5. **Authentication Required:** State transitions commanded by the Operations Center
   (MISSION_ASSIGNED, DEPARTURE_AUTH, REMOTE_ESTOP, MAINTENANCE_REQUEST, FAULT_CLEARED_OC_RESET)
   shall only be accepted if the command carries a valid ECDSA P-256 signature
   verified against the University CA (SR-008, SUB-015).
