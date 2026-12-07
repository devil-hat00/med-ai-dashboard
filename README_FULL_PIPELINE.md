# MED-AI Full Pipeline Demonstration

This package extends the interactive MED-AI dashboard with a lake-sensor telemetry pathway.

**Download/run guide:** read `docs/FULL_DEMONSTRATION_RUNBOOK.md`.

## Quick start
1. Backend: `cd backend && pip install -r requirements.txt && uvicorn main:app --reload --port 8000`
2. Frontend: `cd frontend && npm install && npm run dev`
3. Simulator: `cd simulator && pip install -r requirements.txt && python lake_demo.py`

Open the frontend. The simulator sends a synthetic sample every five seconds to `POST /api/telemetry`; new readings are saved and appear in Water Intelligence and Incident Register.

For physical hardware, see `hardware/esp32_lake_node/esp32_lake_node.ino`. Sensor conversion functions are calibration placeholders and must be replaced with validated coefficients before using actual measurements.

All simulator values and example GPS coordinates are synthetic/demo values. This is not a certified water-testing system.
