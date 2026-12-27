# AquaSCADA | Water treatment simulator

A bilingual, local SCADA training project. Follow water through settling, filtration and storage, compare PID and threshold control, and investigate simulated equipment faults.

[Watch the demo](AquaSCADA-demo.mp4) · [Ghid tehnic în română](GHID.md)

![Live tank levels and pump commands in dark mode](screenshots/dark.png)

## Try a control experiment

Sign in as Admin. Reduce the T-03 target by five percentage points. Compare PID with threshold control using the trend chart. Trigger both filter clogging and pump failure. Acknowledge the alarms, then clear each fault separately. Compare the energy estimate and the mean absolute level error in the minute reports.

| Capability | Behavior |
|---|---|
| Monitoring | Live WebSocket display, event history, CSV and XLSX exports |
| Control | Manual commands, hysteresis or PID with filtered derivative |
| Training | Simulated emergency stop, maintenance lock and separate release and resume actions |
| Administration | Alarm thresholds, daily start/pause window, account-level audit trail |
| Telemetry | Local MQTT topics and ten read-only Modbus TCP input registers |

![Light theme](screenshots/light.png)

## Run on Windows

1. Extract the archive. Install Python 3.13 x64 with pip. Open Porneste.cmd. The first run downloads packages into .runtime.
2. Open http://127.0.0.1:8765 and select RO / EN. The browser remembers the choice.
3. For controls, select Operator or Admin and paste the corresponding key from access.local in this folder. Keys are generated locally on first launch. Keep this file private.
4. Use Opreste.cmd to stop the server. Closing the tab leaves it running.

## Architecture

```mermaid
flowchart LR
    UI[React HMI] -->|HTTP commands| API[FastAPI role checks]
    API --> Plant[Python process model and PID]
    Plant -->|WebSocket| UI
    Plant --> Meter[Energy and performance]
    Meter --> DB[(SQLite)]
    Plant --> DB
    DB --> Files[CSV and Excel]
    Plant --> MQTT[MQTT broker]
    Plant --> MB[Modbus TCP input registers]
```

Local demonstration only. No physical PLC, field equipment or water safety assessment. Monitoring, exports and the local protocols are accessible without login. Roles govern HTTP commands only. Do not expose these services to a network.

## Reproduce the tests

Run `py -3.13 -m unittest test_plant test_operations` for model tests. With the server running, `py -3.13 check_live.py` checks roles, Modbus read/write restrictions, MQTT delivery, WebSocket updates, alarms and exports. It resets the simulation and adds test records. The rejected Modbus write is intentional.

To rebuild the included frontend after editing ui.jsx, run `npm ci` and `npx esbuild ui.jsx --bundle --minify --outfile=static/app.js`.



## Operating rules

Operator and Admin are shared local accounts. The audit identifies the account, not the person using it. Admin can open Settings and audit to see the last 100 accepted commands. Times use the host clock. A start later than the pause time spans midnight. Enabling or changing the schedule immediately applies the current window. Manual overrides last until the next boundary.

Emergency stop and maintenance set simulated flows to zero. An Admin must release the lock, then an authenticated operator must resume. These locks survive restart. This is a training exercise only, with no safety-rated function.

Pump power is estimated from relative flow using assumed ratings of 0.75 and 0.55 kW. Specific energy is measured in kWh per cubic metre delivered. Reports cover approximately one minute of simulated operation. Local settings, audit entries and history live in history.sqlite and are excluded from the distribution.
