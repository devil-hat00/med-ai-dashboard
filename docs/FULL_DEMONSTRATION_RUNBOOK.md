# MED-AI Full Demonstration — Lake-to-Dashboard Pipeline

## 1. End-to-end story to present

**Use case:** demonstrate how a lake-side monitoring point can capture selected water-quality signals, transmit them to a backend, screen the readings, store the records and display trends/alerts in MED-AI.

1. **Choose and document the site** — record site ID, GPS coordinates, date/time, weather, sampler and water-body name. Get permission before entering a site.
2. **Collect a grab sample** — use a clean, parameter-appropriate bottle. For laboratory microbiology, use a sterile bottle supplied by the lab; do not rinse it. Follow the lab's preservation, cooling and holding-time instructions. Label bottle ID, site, depth, time and sampler.
3. **Take field readings** — either lower suitable waterproof probes into a representative location or pump water through a clean flow cell. Keep probes at their specified immersion depth and avoid sediment disturbance. Record temperature, pH, conductivity/TDS, turbidity and dissolved oxygen. Residual chlorine is relevant where chlorinated water is being evaluated; it may not be meaningful for every natural lake.
4. **Condition and digitize** — sensor probes connect to their matching interface/transmitter boards. The interface outputs a safe voltage/current/digital signal for the ESP32. The ESP32 samples the channels, applies calibration coefficients and adds device ID/time/site metadata.
5. **Transmit** — ESP32 sends JSON over Wi-Fi using HTTP POST to `/api/telemetry`. At remote sites, use a cellular modem or LoRa gateway instead of assuming Wi-Fi is available.
6. **Ingest and validate** — FastAPI validates the payload, stores the reading in SQLite and records the device event.
7. **Screen and flag** — the prototype applies transparent illustrative trigger rules and produces a demo score plus Normal/Watch/Critical label. This is not a trained AI model or a regulatory water-quality index.
8. **Visualize and respond** — the React dashboard displays new samples, trends and incident flags. An operator reviews the signal, checks calibration and collects a confirmatory sample if needed.
9. **Confirm in a laboratory** — microbiology (E. coli/total coliform), heavy metals, pesticides and many chemical contaminants require appropriate laboratory methods. The dashboard cannot infer these from the listed probes.

## 2. Suggested prototype hardware

| Component | Role | Notes |
|---|---|---|
| ESP32 DevKit | Edge controller + Wi-Fi | 3.3 V logic; ADC calibration matters |
| pH probe + pH interface board | pH | Use calibration buffers pH 4, 7 and 10 |
| EC/TDS probe + interface | Conductivity/TDS estimate | Calibrate with a known conductivity standard; compensate for temperature |
| Turbidity sensor + interface | Optical turbidity proxy | Use suitable standards; protect optics from bubbles/fouling |
| Waterproof DS18B20 | Temperature | OneWire digital sensor |
| DO probe + transmitter | Dissolved oxygen | Choose galvanic/optical probe and compatible transmitter |
| Free/total chlorine sensor + transmitter | Residual chlorine where applicable | Requires a matched electrochemical transmitter and calibration |
| Waterproof enclosure, cable glands, flow cell | Field protection | Keep electronics dry; only probe heads contact water |
| Battery/power bank + regulated supply | Power | Fuse and protect against reverse polarity/water ingress |
| Optional GPS / GSM-LTE / LoRa | Location / remote connectivity | GPS can come from a phone for a manual demo |

**Important electrical point:** ESP32 GPIO/ADC pins are not 5 V tolerant. Do not connect a sensor board's 5 V analog output directly to an ESP32 pin. Use a compatible 0–3.3 V output, divider or signal conditioner and verify with a multimeter first. Electrochemical probes generally need their specified high-impedance/potentiostat interface; do not wire a bare probe directly to an ADC.

## 3. Software architecture

- Firmware: Arduino IDE + ESP32 Arduino core + ArduinoJson + OneWire + DallasTemperature.
- Transport: HTTP JSON POST over Wi-Fi (demo). Production options: MQTT over TLS, cellular or LoRaWAN gateway.
- Backend: Python 3.10+, FastAPI, Pydantic, SQLite.
- Frontend: React, Vite, Recharts.
- API: `POST /api/telemetry`, `GET /api/dashboard`, `GET /api/samples`, `GET /api/incidents`, `GET /api/devices`.

## 4. Run the software demonstration (no hardware needed)

Terminal A — backend:
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Terminal B — frontend:
```bash
cd frontend
npm install
npm run dev
```
Open the Vite URL, normally `http://localhost:5173`.

Terminal C — simulated lake sensor:
```bash
cd simulator
python -m venv .venv
# Activate it, then:
pip install -r requirements.txt
python lake_demo.py
```

The simulator posts a new synthetic reading every five seconds. Keep the dashboard open and show the Water Intelligence page and Incident Register. Periodically injected outliers demonstrate how flags are created. The simulator explicitly marks all data as synthetic.

## 5. Run with the ESP32

1. Install Arduino IDE and the ESP32 board package.
2. Install ArduinoJson, OneWire and DallasTemperature libraries.
3. Open `hardware/esp32_lake_node/esp32_lake_node.ino`.
4. Enter Wi-Fi credentials and the computer's LAN IP in `API_URL`; `localhost` will not work from the ESP32.
5. Wire only conditioned outputs to the ADC pins in the sketch. Confirm pin mapping and voltage limits.
6. Replace every placeholder conversion formula with calibration coefficients from your actual sensor interface.
7. Upload, open Serial Monitor at 115200 baud and confirm HTTP status 200.
8. The reading should appear in MED-AI Water Intelligence.

The sketch's conversion functions are placeholders. Do not treat their output as accurate until calibrated against traceable standards and verified with a reference method.

## 6. Recommended field sampling procedure

- Obtain site access/permission and complete a site risk assessment.
- Wear suitable gloves and eye protection; never enter the water or sample near unsafe banks/industrial discharge.
- Use a clean sampling pole or sampler where appropriate. Avoid touching the bottle interior/cap liner.
- Collect from a documented depth and position; avoid surface scum and disturbed bottom sediment unless that is the target.
- Measure unstable field parameters promptly and record calibration checks before/after sampling.
- Use separate lab-provided sterile bottles for microbiology; follow the laboratory's chain-of-custody and cold-chain requirements.
- Include field blank/duplicate samples when the study protocol calls for them.
- Dispose of rinse water and consumables responsibly; clean probes between sites to prevent cross-contamination.

## 7. What this prototype can and cannot claim

**Can demonstrate:** acquisition flow, sensor-node metadata, API ingestion, persistent records, simple threshold screening, dashboard visualization and incident workflow.

**Cannot claim:** drinking-water safety, pathogen detection, disease prediction, regulatory compliance, validated WQI, actual lake status, or AI-based prediction. A low turbidity or acceptable pH reading does not establish microbiological safety. Use an accredited laboratory and the applicable standard for decisions.

## 8. Live presentation script (about 3 minutes)

1. Show the lake site and explain the grab-sample bottle and in-situ/flow-cell probes.
2. Point to the ESP32 and explain that sensor interface boards convert probe signals into safe digital/analog readings.
3. Start the backend, frontend and simulator. Explain that the simulator substitutes for hardware during a desk demo.
4. Show the incoming row appearing in Water Intelligence.
5. Point out pH, TDS, turbidity, temperature, DO and chlorine values.
6. Wait for a synthetic outlier; show the flag and new incident in Incident Register.
7. Explain that a flag is a screening alert, not a declaration that water is unsafe.
8. Close with confirmatory laboratory testing and future sensor calibration/field validation.

## 9. Production hardening before a real deployment

Use device identity and key rotation, HTTPS/TLS, role-based operator access, encrypted backups, audit logs, time synchronization, sensor calibration records, drift/fouling diagnostics, offline buffering, robust retry logic, monitoring of battery/network health and a documented data-quality SOP. Replace SQLite with PostgreSQL for multi-user deployment. Validate each sensor and every decision rule against reference measurements before operational use.
