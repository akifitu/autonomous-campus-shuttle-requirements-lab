# System Context Diagram
## Autonomous Campus Shuttle System

**Document:** ARCH-CTX-001 | **Revision:** 1.0 | **Date:** 2026-04-05

This diagram shows the Autonomous Campus Shuttle System (ACSS) in relation to
all external entities with which it interacts. Each arrow represents a defined
interface or information exchange.

---

```mermaid
graph TB
    subgraph External_Actors["External Actors"]
        PASS[👥 Campus Passengers<br/>Students · Faculty · Staff]
        OC[🖥️ Remote Operations Center<br/>University Fleet Management]
        RSU[📡 Roadside Units<br/>V2X Infrastructure / SPAT-MAP]
        CAMPUS_NET[🌐 Campus Network<br/>Wi-Fi / LTE / Fiber]
        CHARGING[⚡ Charging Infrastructure<br/>Depot Charging Stations]
        MAINT[🔧 Maintenance Technicians<br/>Trained Service Personnel]
        GNSS[🛰️ GNSS Constellation<br/>GPS / GLONASS / Galileo]
        WEATHER[🌧️ Physical Environment<br/>Weather · Obstacles · Pedestrians]
        OTHER_VEH[🚗 Other Vehicles<br/>Campus Traffic]
        MAP_SVC[🗺️ HD Map Update Service<br/>Operations Center GIS]
    end

    subgraph ACSS["Autonomous Campus Shuttle System"]
        direction TB
        SHUTTLE["🚌 Autonomous Campus Shuttle<br/>─────────────────────────<br/>Perception · Navigation<br/>Drive-by-Wire · Safety Monitor<br/>Passenger Mgmt · V2X Comms"]
    end

    %% Passenger interactions
    PASS -->|Boards / Alights<br/>Physical presence| SHUTTLE
    SHUTTLE -->|Route info · ETA · Status<br/>ICD-004 Passenger HMI| PASS
    PASS -->|Emergency intercom request<br/>ICD-004| SHUTTLE

    %% Operations center interactions
    OC -->|Mission commands · Emergency stop<br/>MQTT/TLS 1.3 ICD-003| SHUTTLE
    SHUTTLE -->|Telemetry · Alerts · Faults<br/>MQTT/TLS 1.3 ICD-003| OC
    OC -->|HD Map updates<br/>Secure download| SHUTTLE

    %% V2X infrastructure
    RSU -->|SPAT · MAP messages<br/>DSRC IEEE 802.11p| SHUTTLE
    SHUTTLE -->|BSM broadcasts<br/>DSRC / C-V2X ICD-003| RSU
    SHUTTLE -->|BSM broadcasts<br/>DSRC / C-V2X| OTHER_VEH
    OTHER_VEH -->|BSM from other vehicles<br/>DSRC / C-V2X| SHUTTLE

    %% Network
    SHUTTLE <-->|Telemetry channel<br/>LTE / Wi-Fi| CAMPUS_NET
    CAMPUS_NET <-->|Backhaul| OC

    %% Infrastructure
    CHARGING -->|DC fast charge<br/>CCS Combo 2 connector| SHUTTLE
    SHUTTLE -->|Battery SOC request<br/>Charge authorization| CHARGING

    %% Maintenance
    MAINT -->|Physical maintenance<br/>Diagnostic interface (OBD-II / Ethernet)| SHUTTLE
    SHUTTLE -->|Diagnostic data · Fault codes<br/>Maintenance HMI| MAINT

    %% Environment
    GNSS -->|PVT fix · PPS signal<br/>L1/L2 GNSS| SHUTTLE
    WEATHER -->|Physical stimulus<br/>LiDAR/camera input| SHUTTLE
    MAP_SVC -->|Geofence updates<br/>Route changes| OC

    %% Styling
    style ACSS fill:#1a3a5c,color:#ffffff,stroke:#4a9eda,stroke-width:3px
    style SHUTTLE fill:#2d6ca2,color:#ffffff,stroke:#4a9eda,stroke-width:2px
    style External_Actors fill:#f0f4f8,stroke:#cccccc,stroke-width:1px
    style PASS fill:#e8f5e9,stroke:#388e3c
    style OC fill:#e3f2fd,stroke:#1565c0
    style RSU fill:#fff3e0,stroke:#e65100
    style CAMPUS_NET fill:#f3e5f5,stroke:#6a1b9a
    style CHARGING fill:#e8eaf6,stroke:#283593
    style MAINT fill:#fce4ec,stroke:#880e4f
    style GNSS fill:#e0f2f1,stroke:#00695c
    style WEATHER fill:#efebe9,stroke:#4e342e
    style OTHER_VEH fill:#fff8e1,stroke:#f57f17
    style MAP_SVC fill:#e8f5e9,stroke:#2e7d32
```

---

## Interface Summary Table

| Interface | Direction | Protocol/Medium | ICD Reference |
|-----------|-----------|-----------------|---------------|
| Passenger Boarding/Alighting | Bidirectional (physical) | Physical presence | N/A (physical) |
| Passenger HMI | Shuttle → Passenger | Touch/Audio/Visual | ICD-004 |
| Emergency Intercom | Passenger → OC via Shuttle | Voice (G.711) | ICD-004 |
| Mission Commands | OC → Shuttle | MQTT over TLS 1.3 | ICD-003 |
| Telemetry & Alerts | Shuttle → OC | MQTT over TLS 1.3 | ICD-003 |
| HD Map Updates | OC → Shuttle | HTTPS (Secure download) | ICD-003 |
| V2X BSM Broadcast | Shuttle → RSU/Vehicles | DSRC / C-V2X | ICD-003 |
| SPAT/MAP Reception | RSU → Shuttle | DSRC IEEE 802.11p | ICD-003 |
| Campus Network | Bidirectional | LTE / Wi-Fi | ICD-003 |
| DC Charging | Infrastructure → Shuttle | CCS Combo 2 (DC) | N/A (power) |
| GNSS Positioning | Constellation → Shuttle | L1/L2 RF | N/A (RF) |
| Maintenance Diagnostics | Bidirectional | Ethernet / OBD-II | N/A (diagnostic) |

---

## System Boundary Notes

1. **Within system boundary:** All six subsystems (Perception, Navigation,
   Drive-by-Wire, Passenger Management, V2X Communication, Safety Monitor),
   plus the vehicle chassis, power system, and onboard compute hardware.

2. **Outside system boundary:** Campus road infrastructure, GNSS satellites,
   remote operations center software, charging station controllers, and the
   campus network backbone.

3. **Interface responsibility:** The Autonomous Campus Shuttle System is
   responsible for conforming to all external interface standards listed in
   ICD-003 (V2X) and ICD-004 (HMI). External parties are responsible for
   their own interface compliance.
