# Project Purpose — Autonomous Campus Shuttle System (ACSS)

## 1. Mission Statement

The Autonomous Campus Shuttle System (ACSS) shall provide Greenfield University with a safe, accessible, and energy-efficient autonomous electric shuttle service connecting the North, Central, and South campuses. The system shall reduce private vehicle use on campus, improve mobility for passengers with disabilities, and serve as a living laboratory for autonomous vehicle research.

## 2. Scope

| In Scope | Out of Scope |
|---|---|
| Autonomous operation within geofenced campus roads | Operation on public highways |
| Electric vehicles with onboard autonomy stack | Internal combustion or hybrid vehicles |
| Designated stop infrastructure | On-demand kerb-side pickup |
| Fleet management and remote monitoring | Third-party ride-share integration |
| Emergency override and manual recovery | Full SAE Level 5 driverless taxi operation |

The ACSS operates at SAE Automation Level 4: fully autonomous within the defined operational design domain (ODD), with a remote operator capable of issuing safe-stop commands.

## 3. Operational Design Domain (ODD)

- **Geography:** Greenfield University campus road network (7.4 km of designated shuttle corridors).
- **Speed:** Maximum 25 km/h on campus roads; 10 km/h in pedestrian-heavy zones.
- **Weather:** Operational in dry, rain, and light-fog conditions. Service suspended in heavy snow or ice (>2 cm accumulation).
- **Time of operation:** 07:00–23:00, Monday to Friday; 09:00–18:00, weekends and public holidays.
- **Traffic:** Mixed with cyclists, pedestrians, and slow-moving service vehicles. No opposing traffic lanes.

## 4. Operational Concept

The ACSS operates as a fixed-route, scheduled service with six stops across three campuses. Vehicles depart on a fixed headway of 10 minutes during peak hours (08:00–10:00, 16:00–18:00) and 20 minutes otherwise. A remote operations centre (ROC) monitors all vehicles continuously and can issue safe-stop, hold, or re-route commands. Passengers board and alight at designated stops; boarding is free of charge and requires no ticketing.

In the event of a system fault, obstacle blockage exceeding 3 minutes, or emergency activation, the vehicle enters a safe state: hazard lights active, doors open, propulsion disabled, ROC alert triggered.

## 5. System Context Diagram (Text Representation)

```
                        ┌───────────────────────────────────────┐
                        │        Campus Road Network            │
                        │   ┌─────────┐       ┌─────────┐      │
  Passengers ──────────►│   │ Shuttle │◄─────►│ Shuttle │      │
                        │   │ Vehicle │       │ Vehicle │      │
  Campus Safety ───────►│   └────┬────┘       └────┬────┘      │
                        │        │ 4G/5G            │           │
                        └────────┼──────────────────┼───────────┘
                                 │                  │
                        ┌────────▼──────────────────▼───────────┐
                        │     Remote Operations Centre (ROC)    │
                        │  Fleet Mgmt │ Monitoring │ Dispatch   │
                        └────────────────────────────────────────┘
                                         │
                        ┌────────────────▼───────────────────────┐
                        │           Stop Infrastructure          │
                        │  Digital displays │ Emergency phones  │
                        └────────────────────────────────────────┘
```

## 6. Key Constraints

- **Safety-critical designation:** The ACSS is classified as a safety-critical system. All safety requirements are marked with priority `SAFETY` and must achieve verification status `Passed` before any revenue service.
- **Budget constraint:** Infrastructure and vehicle procurement is capped at a fictional budget of £4.2 million across a 5-year programme.
- **Regulatory:** The system must comply with the UK Automated Vehicles Act (fictional reference), campus ADA-equivalent accessibility standards, and GDPR for passenger data.
- **Interoperability:** The fleet management system must expose a standard REST API to integrate with the University's existing campus management platform.

## 7. Success Criteria

The programme will be considered successful if, after 12 months of operation:

1. Average schedule adherence is ≥ 92% of trips within ±2 minutes.
2. Zero safety incidents attributable to system malfunction.
3. Passenger satisfaction score ≥ 4.0 / 5.0 in quarterly survey.
4. Energy consumption per passenger-km is ≤ 0.18 kWh.
5. System availability during operating hours ≥ 99.5%.
