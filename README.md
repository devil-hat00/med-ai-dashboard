# MED-AI — Community Intelligence Dashboard

An interactive full-stack prototype for community water-quality monitoring.

## Stack
- Frontend: React + Vite + Recharts + Lucide
- Backend: FastAPI + SQLite
- API: REST, with CSV import/export and a transparent demo analysis engine

## Quick start

### 1) Backend
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

### 2) Frontend (new terminal)
```bash
cd frontend
npm install
npm run dev
```
Open the URL printed by Vite (normally http://localhost:5173).

The frontend expects the API at `http://localhost:8000`. Set `VITE_API_URL` in `frontend/.env` if needed.

## Features
- Overview KPIs, trend charts, sample status mix and site-level monitoring
- Water intelligence table with search, status and site filters
- Add sample form and sample detail view
- Run a transparent rule-based sample analysis
- Incident register with status updates
- CSV import and export
- SQLite persistence; database is created and seeded automatically on first run
- API documentation at `/docs`

## Important prototype limitations
This project ships with **synthetic demo records**. The analysis is a simple illustrative rule-based screening function, not a validated AI model, clinical diagnosis, drinking-water certification, or regulatory assessment. It does not connect to physical sensors by default. Calibrate sensors, validate methods, and consult applicable local standards and qualified water-testing laboratories before making safety decisions. Never use this prototype alone to declare water safe or unsafe.

## CSV import format
Required columns: `site_id, site_name, sampled_at, ph, tds, turbidity, temperature, dissolved_oxygen`
Optional columns: `chlorine, notes`
- Dates should be ISO 8601 (for example `2026-11-21T09:30:00`).
- Import accepts a CSV file from the Water Intelligence page.


## Full lake-to-dashboard demonstration
See `README_FULL_PIPELINE.md` and `docs/FULL_DEMONSTRATION_RUNBOOK.md`. The package includes an ESP32 firmware example and a synthetic telemetry simulator.
