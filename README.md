# MED-AI — Smart Community Health Intelligence Platform

<p align="center">
  <strong>An Integrated Platform for Community Water Quality Monitoring, Intelligent Analysis, and Incident Management</strong>
</p>

<p align="center">
  <a href="https://med-ai-dashboard-delta.vercel.app">Live Demo</a> •
  <a href="https://med-ai-dashboard-h5h8.onrender.com/docs">API Documentation</a> •
  <a href="https://github.com/devil-hat00/med-ai-dashboard">GitHub Repository</a>
</p>

---

## Overview

**MED-AI (Community Intelligence Platform)** is a web-based water-quality monitoring and community intelligence system designed to collect, analyze, visualize, and manage water-quality information from multiple monitoring sites.

The platform combines a modern React dashboard with a Python FastAPI backend to provide centralized monitoring, sample analysis, incident tracking, CSV-based data management, and support for device telemetry.

It aims to make water-quality information easier to understand, monitor, and manage through an interactive dashboard and a centralized data management system.

## Live Deployment

| Component | Platform | Link |
|---|---|---|
| Frontend | Vercel | [Open MED-AI](https://med-ai-dashboard-delta.vercel.app) |
| Backend API | Render | [Backend Service](https://med-ai-dashboard-h5h8.onrender.com) |
| API Documentation | FastAPI / Swagger | [Explore API](https://med-ai-dashboard-h5h8.onrender.com/docs) |
| Source Code | GitHub | [View Repository](https://github.com/devil-hat00/med-ai-dashboard) |

## Key Features

### 1. Interactive Intelligence Dashboard
- Centralized monitoring dashboard.
- Key performance indicators for water-quality samples.
- Average quality score and flagged sample statistics.
- Critical site and open incident monitoring.
- Water-quality trend visualization.
- Sample status distribution.
- Recent monitoring records.

### 2. Water Quality Analysis
- Automated analysis of water-quality measurements.
- pH level evaluation.
- Total Dissolved Solids (TDS) monitoring.
- Turbidity assessment.
- Temperature monitoring.
- Dissolved oxygen analysis.
- Residual chlorine evaluation.
- Classification into Normal, Watch, and Critical categories.

### 3. Sample Management
- Create and store water-quality samples.
- Retrieve sample records.
- Search and filter samples.
- Analyze individual samples.
- Maintain sample-level analysis results.

### 4. Incident Management
- Automatic incident generation for critical sample results.
- Incident severity classification.
- Incident status tracking.
- Update incident status to Open, Investigating, or Resolved.

### 5. Multi-Site Monitoring
- Manage monitoring records from multiple sites.
- Identify monitoring locations.
- Track sample counts and average quality scores by site.
- View site-level monitoring information.

### 6. CSV Data Management
- Import water-quality records through CSV files.
- Validate required CSV columns.
- Export sample records into CSV format.
- Support external data collection and reporting workflows.

### 7. Device Telemetry Integration
- REST API endpoint for receiving device telemetry.
- Support for ESP32-based monitoring integrations.
- Device identification and site association.
- GPS coordinate capture.
- Device event tracking.
- Optional device-key authentication.

---

## System Architecture

The application follows a frontend-backend architecture.

```text
             USER
               |
               v
       React + Vite Frontend
            (Vercel)
               |
               | HTTPS / REST API
               |
               v
         FastAPI Backend
             (Render)
               |
       +-------+--------+
       |       |        |
       v       v        v
   Analysis  Database  Telemetry
    Engine   (SQLite)   Endpoint
       |       |        ^
       |       |        |
       v       v        |
   Incidents  Samples   ESP32 /
    & Scores  & Events  Simulator
```

### Architecture Components

| Component | Responsibility |
|---|---|
| React Frontend | User interface and dashboard visualization |
| Vite | Frontend development and production build |
| FastAPI | REST API and backend services |
| SQLite | Local relational data storage |
| Analysis Engine | Rule-based water-quality screening |
| Telemetry API | Device data ingestion |
| Vercel | Frontend hosting |
| Render | Backend hosting |

---

## Technology Stack

### Frontend
- React.js
- JavaScript (JSX)
- Vite
- CSS
- HTML5

### Backend
- Python
- FastAPI
- Pydantic
- Uvicorn
- SQLite3

### Data Processing
- Python CSV module
- JSON
- Rule-based analysis engine

### Hardware and Simulation
- ESP32 integration support
- Device telemetry API
- Python-based simulator components

### Deployment and Version Control
- Git
- GitHub
- Vercel
- Render

---

## Water Quality Analysis Logic

MED-AI implements a rule-based screening engine to evaluate incoming water-quality measurements.

The current illustrative screening thresholds include:

| Parameter | Screening Threshold |
|---|---|
| pH | 6.5 – 8.5 |
| TDS | Above 500 mg/L |
| Turbidity | Above 5 NTU |
| Dissolved Oxygen | Below 5 mg/L |
| Residual Chlorine | Below 0.2 mg/L |

### Classification

**Normal:** No configured screening conditions are triggered.

**Watch:** One or more screening conditions are triggered without a critical pH or turbidity condition.

**Critical:** The pH or turbidity screening condition is triggered.

The system also calculates a quality score based on configured penalties and measurement values.

> **Important:** These thresholds are illustrative application screening rules, not a regulatory certification or determination of drinking-water safety. Actual water safety requires appropriate laboratory testing and applicable regulatory standards.

---

## Project Structure

```text
MED-AI_Full_Pipeline_Demo/
│
├── backend/
│   ├── main.py
│   ├── med_ai.db
│   ├── requirements.txt
│   └── sample_import.csv
│
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   └── style.css
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── hardware/
│
├── simulator/
│
├── docs/
│
├── README.md
└── README_FULL_PIPELINE.md
```

---

## Installation and Local Setup

Follow these instructions to run the project locally.

### Prerequisites

Install the following:

- Python 3.10 or later
- Node.js and npm
- Git
- Visual Studio Code (recommended)

### 1. Clone the Repository

```bash
git clone https://github.com/devil-hat00/med-ai-dashboard.git

cd med-ai-dashboard
```

### 2. Configure the Backend

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

**Windows:**
```powershell
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/docs
```

### 3. Configure the Frontend

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create a `.env` file inside the frontend directory:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Start the frontend development server:

```bash
npm run dev
```

Open the local application:

```text
http://localhost:5173
```

---

## API Reference

The backend exposes RESTful API endpoints through FastAPI.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Check backend health |
| GET | `/api/dashboard` | Retrieve dashboard metrics |
| GET | `/api/samples` | Retrieve water-quality samples |
| POST | `/api/samples` | Create a new sample |
| POST | `/api/samples/{sample_id}/analyze` | Analyze an existing sample |
| GET | `/api/incidents` | Retrieve incidents |
| PATCH | `/api/incidents/{incident_id}` | Update incident status |
| GET | `/api/sites` | Retrieve site statistics |
| GET | `/api/export` | Export sample data as CSV |
| POST | `/api/import` | Import sample data from CSV |
| POST | `/api/telemetry` | Receive device telemetry |
| GET | `/api/devices` | Retrieve registered device activity |

Full interactive API documentation:

[MED-AI Swagger Documentation](https://med-ai-dashboard-h5h8.onrender.com/docs)

---

## Deployment Architecture

The application is deployed using separate hosting services for the frontend and backend.

### Frontend Deployment — Vercel

- Connected to the GitHub repository.
- Root directory: `frontend`.
- Framework preset: Vite.
- Build command: `npm run build`.
- Output directory: `dist`.
- Environment variable:

```env
VITE_API_BASE_URL=https://med-ai-dashboard-h5h8.onrender.com
```

### Backend Deployment — Render

- Connected to the GitHub repository.
- Root directory: `backend`.
- Runtime: Python 3.
- Build command:

```bash
pip install -r requirements.txt
```

- Start command:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

- CORS is configured to permit the deployed frontend origin.

**Deployment consideration:** The current backend uses SQLite. Render's free instance filesystem is ephemeral, so persistent database storage must be configured before relying on long-term production data.

---

## Future Enhancements

Potential areas for further development include:

- Advanced machine-learning-based water-quality prediction.
- Real-time IoT sensor monitoring.
- Live device connectivity and monitoring.
- Geographic monitoring through interactive maps.
- Advanced anomaly detection.
- Automated notifications for critical incidents.
- Role-based authentication and access control.
- PostgreSQL integration for persistent data storage.
- Advanced analytics and historical reporting.
- Expanded simulation and hardware testing.

These are proposed enhancements, not claims of currently implemented functionality.

---

## Contributing

Contributions, suggestions, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Test the functionality.
5. Submit a pull request.

```bash
git checkout -b feature/your-feature-name

git add .

git commit -m "Add: your feature description"

git push origin feature/your-feature-name
```

---

## Disclaimer

MED-AI is an educational and technical demonstration platform for water-quality monitoring and data analysis.

Its automated screening results are not a substitute for certified laboratory testing, professional assessment, or official regulatory compliance checks.

---

## Author & Project

**MED-AI — Smart Community Health Intelligence Platform**

GitHub: [devil-hat00](https://github.com/devil-hat00)

Repository: [med-ai-dashboard](https://github.com/devil-hat00/med-ai-dashboard)

Live Application: [MED-AI Dashboard](https://med-ai-dashboard-delta.vercel.app)

Backend API: [MED-AI API](https://med-ai-dashboard-h5h8.onrender.com)

---

<p align="center">
  <strong>MED-AI</strong><br/>
  Building smarter approaches to community water-quality monitoring through technology and data intelligence.
</p>
