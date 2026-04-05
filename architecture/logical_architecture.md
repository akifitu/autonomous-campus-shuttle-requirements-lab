# Logical Architecture — Block Diagram
## Autonomous Campus Shuttle System

**Document:** ARCH-LOG-001 | **Revision:** 1.0 | **Date:** 2026-04-05

This document presents the logical architecture of the Autonomous Campus Shuttle
System, decomposed into six functional subsystems with their internal components
and inter-subsystem data flows.

---

## Subsystem Block Diagram

```mermaid
block-beta
    columns 3

    block:PERCEPTION["🔍 PERCEPTION SUBSYSTEM"]:1
        columns 1
        LIDAR["LiDAR Array\n(4× VLP-32C, 360°)"]
        CAMERAS["Camera Array\n(6× 1080p, surround)"]
        RADAR["Radar Units\n(4× 77 GHz, front/rear)"]
        FUSION["Sensor Fusion\nProcessor"]
        OBJ_DET["Object Detection\n& Classification\n(Neural Networks)"]
        HEALTH_MON["Sensor Health\nMonitor"]
    end

    block:NAVIGATION["🗺️ NAVIGATION SUBSYSTEM"]:1
        columns 1
        GNSS_RX["GNSS Receiver\n(L1/L2 RTK)"]
        IMU["IMU\n(6-DOF, tactical grade)"]
        LOCALIZ["Localization Engine\n(LiDAR-to-Map + GNSS/IMU)"]
        HD_MAP["HD Map Store\n(Lane-level, 0.05 m)"]
        PATH_PLAN["Path Planner\n(Frenet-frame MPC)"]
        GEOFENCE["Geofence\nEnforcement"]
    end

    block:DBW["⚙️ DRIVE-BY-WIRE SUBSYSTEM"]:1
        columns 1
        STEER_ECU["Steering ECU\n(EPS actuator)"]
        BRAKE_ECU["Brake ECU\n(EMB + hydraulic)"]
        THROTTLE_ECU["Throttle / Motor\nController (BEV)"]
        SPEED_LIM["Speed Limiter\n(Hardware-enforced)"]
        CAN_GW["CAN Gateway\n(ISO 11898-2)"]
        BATT_MGR["Battery Management\nSystem (BMS)"]
    end

    block:PASSMGMT["🚌 PASSENGER MANAGEMENT SUBSYSTEM"]:1
        columns 1
        DOOR_CTRL["Door & Ramp\nController"]
        INTERLOCK["Door Interlock\n(Hardware)"]
        OCC_SENSE["Occupancy Sensing\n(Load + Optical)"]
        HMI_DISP["HMI Display\n(10.1\" Touchscreen)"]
        INTERCOM["Intercom Unit\n(Full-duplex G.711)"]
        AUDIO_SYS["Audio Announcement\nSystem"]
    end

    block:V2X["📡 V2X COMMUNICATION SUBSYSTEM"]:1
        columns 1
        DSRC_RADIO["DSRC Radio\n(IEEE 802.11p)"]
        CV2X_RADIO["C-V2X Radio\n(3GPP Rel-14 PC5)"]
        LTE_MODEM["LTE Modem\n(4G/5G Cellular)"]
        V2X_STACK["V2X Protocol Stack\n(SAE J2735)"]
        MQTT_CLIENT["MQTT Client\n(TLS 1.3, QoS-2)"]
        PKI_MGMT["PKI / Certificate\nManager"]
    end

    block:SAFETY["🛡️ SAFETY MONITOR SUBSYSTEM"]:1
        columns 1
        WATCHDOG["Hardware Watchdog\n(200 ms heartbeat)"]
        STATE_MACH["Mode State Machine\n(6 operational modes)"]
        FAULT_ARB["Fault Arbitration\nEngine"]
        EVENT_LOG["Event Logger\n(SHA-256 hash chain)"]
        REMOTE_CMD["Remote Command\nProcessor"]
        EMERG_CTRL["Emergency\nController"]
    end
```

---

## Inter-Subsystem Data Flow Diagram

```mermaid
flowchart TD
    %% External
    ENV([🌍 Physical Environment])
    OC([🖥️ Operations Center])
    RSU([📡 RSU / Other Vehicles])
    PASS([👥 Passengers])

    %% Subsystems
    PERC[PERCEPTION]
    NAV[NAVIGATION]
    DBW[DRIVE-BY-WIRE]
    PM[PASSENGER MANAGEMENT]
    V2X[V2X COMMUNICATION]
    SM[SAFETY MONITOR]

    %% Environment → Perception
    ENV -->|"LiDAR returns\nCamera frames\nRadar echoes"| PERC

    %% Perception → Navigation
    PERC -->|"Fused environment model\n(object list, 10 Hz)"| NAV

    %% Perception → Safety Monitor
    PERC -->|"Sensor health status\nFault flags (< 1 s)"| SM

    %% Navigation → Drive-by-Wire
    NAV -->|"Path trajectory\nSteering + speed commands\n(20 ms cycle)"| DBW

    %% Navigation → Safety Monitor
    NAV -->|"Position estimate\nGeofence proximity\nPlanning status"| SM

    %% Safety Monitor → Drive-by-Wire
    SM -->|"Mode permissions\nEmergency brake command\nSpeed mode (normal/degraded)"| DBW

    %% Safety Monitor → Navigation
    SM -->|"Operational mode\nDegradation level\nAllowed speed"| NAV

    %% Safety Monitor → V2X
    SM -->|"System alerts\nFault notifications\nEvent log excerpts"| V2X

    %% V2X → Safety Monitor
    V2X -->|"Remote commands\n(authenticated)\nEmergency stop"| SM

    %% V2X → Navigation
    V2X -->|"SPAT/MAP data\nRoute advisories\nHD map updates"| NAV

    %% V2X ↔ OC
    OC <-->|"MQTT/TLS 1.3\nTelemetry / Commands"| V2X

    %% V2X ↔ RSU
    RSU <-->|"DSRC / C-V2X\nBSM / SPAT / MAP"| V2X

    %% Passenger Management ↔ Passengers
    PASS <-->|"HMI interaction\nIntercom voice\nEmergency button"| PM

    %% Passenger Management → Safety Monitor
    PM -->|"Door/ramp state\nOccupancy count\nInterlock status"| SM

    %% Passenger Management → V2X
    PM -->|"Occupancy data\nPassenger alerts\nIntercom relay"| V2X

    %% Safety Monitor → Passenger Management
    SM -->|"Mode commands\n(allow boarding, close doors)"| PM

    %% DBW chassis feedback
    DBW -->|"Actual speed\nActual steering angle\nBrake status\nBattery SOC"| SM
    DBW -->|"Odometry (wheel speeds)"| NAV

    %% Styling
    style PERC fill:#1565c0,color:#fff,stroke:#4a9eda
    style NAV fill:#2e7d32,color:#fff,stroke:#66bb6a
    style DBW fill:#4a148c,color:#fff,stroke:#ab47bc
    style PM fill:#e65100,color:#fff,stroke:#ff9800
    style V2X fill:#00695c,color:#fff,stroke:#26a69a
    style SM fill:#b71c1c,color:#fff,stroke:#ef5350
    style ENV fill:#efebe9,stroke:#795548
    style OC fill:#e3f2fd,stroke:#1565c0
    style RSU fill:#fff3e0,stroke:#e65100
    style PASS fill:#e8f5e9,stroke:#388e3c
```

---

## Compute Architecture

```mermaid
flowchart LR
    subgraph ONBOARD["Onboard Compute Platform"]
        GPU_NODE["GPU Processing Node\nNVIDIA Orin 32 TOPS\n• Neural net inference\n• Sensor fusion\n• Path planning"]
        CPU_NODE["Mission Computer\n(x86, Redundant PSU)\n• Navigation\n• V2X stack\n• MQTT client\n• Event logging"]
        SAFETY_MCU["Safety MCU\n(ARM Cortex-M7, ASIL-D)\n• Hardware watchdog\n• Mode state machine\n• Emergency controller\n• CAN gateway"]
        STORAGE["Tamper-Evident Storage\n(NVMe SSD, 2TB)\n• 72-hr event log\n• HD map store\n• Hash-chain integrity"]
    end

    GPU_NODE <-->|"PCIe Gen4\n(fused object list)"| CPU_NODE
    CPU_NODE <-->|"Ethernet + UART\n(mode commands\nsafety flags)"| SAFETY_MCU
    SAFETY_MCU <-->|"CAN bus\n(actuator commands)"| CHASSIS[(Vehicle Chassis\nActuators)]
    CPU_NODE <-->|"NVMe\n(log writes / map reads)"| STORAGE
```

---

## Subsystem Allocation Summary

| Subsystem | Primary Hardware | Key Software Components | Requirements Allocated |
|-----------|-----------------|------------------------|----------------------|
| Perception | GPU Node + 4× LiDAR + 6× Camera + 4× Radar | ROS2 perception pipeline, CNN inference (YOLO-based), Kalman filter fusion | SR-001, SR-010, SR-014, SR-015, SUB-001–004 |
| Navigation | GPU/CPU Node + GNSS + IMU | HD map manager, LiDAR-SLAM localizer, MPC path planner, geofence enforcer | SR-002, SR-003, SR-015, SR-019, SUB-005–008 |
| Drive-by-Wire | Safety MCU + CAN Gateway + BMS | Trajectory tracker, speed limiter, CAN message handler, BMS interface | SR-002, SR-006, SR-007, SR-012, SUB-009–011 |
| Passenger Management | CPU Node + Door/Ramp ECU + HMI hardware | Door state machine, occupancy estimator, HMI application, TTS engine | SR-005, SR-013, SR-018, SUB-012–013 |
| V2X Communication | CPU Node + DSRC/C-V2X radio + LTE modem | SAE J2735 stack, MQTT client, PKI manager, TLS 1.3 handler | SR-008, SR-009, SR-016, SR-018, SUB-014–015 |
| Safety Monitor | Safety MCU (ASIL-D) + dedicated HW watchdog | Mode state machine, fault arbiter, event logger, remote command processor | SR-010, SR-011, SR-012, SR-020, SUB-016–018 |
