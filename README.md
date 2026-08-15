# SwasthyaSetu AI 🏥

**Rural & Tribal Healthcare Access Agent**
> AI-powered healthcare access for every village.

**Gujarat Hackathon 2026 | Challenge 19: Rural & Tribal Healthcare Access Agent**

[![IBM Granite Powered](https://img.shields.io/badge/IBM%20Granite-Powered-0f62fe?style=flat-square&logo=ibm)](https://www.ibm.com/watsonx)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61dafb?style=flat-square&logo=react)](https://react.dev)
[![Python](https://img.shields.io/badge/Python-3.11-3776ab?style=flat-square&logo=python)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](./LICENSE)

---

## The Problem

Tribal belts in Gujarat — The Dangs, Narmada, and Chhota Udepur — face critical healthcare-access challenges that affect millions of people:

| Challenge | Impact |
|-----------|--------|
| Long distances to facilities | Patients in remote villages travel 30–80 km to reach a PHC or district hospital |
| Specialist shortages | Primary Health Centres are often staffed by only one general physician |
| ASHA worker overload | A single ASHA worker covers 800–1000 households with no digital coordination tools |
| Difficulty identifying urgent cases | Without triage tools, life-threatening cases like cardiac events or obstetric emergencies are often recognised too late |
| Language barriers | Patients communicate in Gujarati and tribal dialects (Bhili, Gamit, Kokna) that most health software cannot understand |
| Medicine stock management | PHCs run out of essential medicines (ORS, iron tablets, antibiotics) with no early-warning system |
| Patient follow-up tracking | Post-triage follow-ups are tracked manually on paper, leading to missed critical visits |

These gaps result in preventable deaths, delayed treatment, and overwhelmed healthcare workers. SwasthyaSetu AI was built to close them.

---

## Our Solution

SwasthyaSetu AI is a multi-agent, AI-powered healthcare triage and coordination platform designed specifically for rural and tribal communities in Gujarat. It puts a smart healthcare assistant in the hands of ASHA workers, PHC staff, and patients alike — one that understands Gujarati, recognises emergencies instantly, coordinates teleconsultations, manages medicine inventory, and keeps follow-up visits from falling through the cracks.

The system uses **IBM Granite** (`ibm/granite-3-8b-instruct`) through **IBM watsonx.ai** as its language intelligence backbone — extracting structured symptoms from free-form Gujarati and English text, generating severity reasoning, creating patient-friendly explanations, and producing actionable ASHA worker summaries. All AI output is gated through deterministic safety rules, so emergencies are never under-classified.

---

## Features

| Feature | User | Details |
|---------|------|---------|
| **AI Symptom Triage** | Patient / ASHA Worker | Type or describe symptoms in Gujarati or English; IBM Granite extracts structured symptoms and classifies severity (GREEN / YELLOW / ORANGE / RED) |
| **Deterministic Emergency Detection** | All users | Rule-based red-flag detection for chest pain, breathing difficulty, unconsciousness, severe bleeding, obstetric emergencies, snake bites, and more — AI cannot downgrade these |
| **Patient-Friendly Explanations** | Patient | Granite generates reassuring, jargon-free explanations of triage results with Gujarati-script key phrases for Gujarati-speaking patients |
| **Teleconsultation Booking** | Patient / ASHA Worker | Browse available doctors by specialisation, view real-time slots, and book appointments directly from the triage result screen |
| **Automatic Follow-Up Scheduling** | ASHA Worker | For YELLOW and ORANGE cases, the system automatically schedules a follow-up visit with the patient's assigned ASHA worker |
| **ASHA Worker Dashboard** | ASHA Worker | Centralised view of assigned patients, due follow-ups, triage history, and today's pending tasks |
| **AI Patient History Summary** | ASHA Worker | Before a home visit, ASHA workers can generate an AI-written summary of a patient's last 10 triage sessions and key health concerns |
| **Medicine Inventory Management** | PHC Staff | Real-time stock levels for all 15 essential medicines across three PHCs; automated LOW STOCK / OUT OF STOCK alerts |
| **AI Stock Analysis** | PHC Staff | IBM Granite analyses stock data and generates prioritised restocking recommendations with seasonal disease-pattern observations |
| **Multi-PHC Dashboard** | PHC Staff / Admin | Overview of triage volumes, appointment statistics, medicine alerts, and follow-up compliance across all PHCs |
| **Role-Based Access Control** | All users | Four roles (Patient, ASHA Worker, PHC Staff, Admin) with distinct permissions enforced at every API endpoint |
| **Notification System** | All users | In-app notifications for emergency triage alerts, low stock warnings, appointment confirmations, and follow-up reminders |
| **Gujarati Language Support** | Patient / ASHA Worker | Language detection via Unicode range heuristics; Gujarati–English symptom keyword mapping as a pre-processing layer before Granite NLP |
| **Development / Demo Mode** | Developers | `DEVELOPMENT_MODE=true` activates a built-in mock that simulates Granite responses — full demo without IBM credentials |
| **Auto Database Seeding** | Developers | On first startup with an empty database, realistic demo data is automatically seeded: 20 patients, 5 doctors, 3 PHCs, 15 medicines, 10 triage sessions, 8 appointments, 10 follow-ups |

---

## Multi-Agent Architecture

The triage pipeline is orchestrated through four specialised agents, each with a single responsibility:

```mermaid
graph TD
    Patient([Patient / ASHA Worker]) --> |Voice or Text Input| ORC[Healthcare Agent Orchestrator]
    ORC --> VTA[Agent 1: VoiceTriageAgent\nSymptom Extraction & Language Detection]
    VTA --> |Structured TriageInput| SA[Agent 2: SeverityAgent\nUrgency Classification]
    SA --> |RED Flag| SAFE[Safety Layer\nDeterministic Red-Flag Rules]
    SAFE --> |Emergency| EMG[Emergency Response\nSkip AI — Return immediately]
    SA --> |Non-Emergency| REC[Agent 3: TeleconsultAgent\nSpecialisation Recommendation]
    REC --> EXP[IBM Granite\nPatient-Friendly Explanation]
    EXP --> MFA[Agent 4: MedicineFollowUpAgent\nAuto Follow-Up Scheduling]
    MFA --> DB[(SQLite / PostgreSQL\nDatabase)]
    VTA --> GR[IBM Granite LLM\nibm/granite-3-8b-instruct]
    SA --> GR
    GR --> |JSON-validated response| SA
    DB --> |Patient & Triage Data| ORC
    ORC --> |TriageOut| Patient
```

### Agent Responsibilities

| Agent | Class | Responsibility |
|-------|-------|---------------|
| **Orchestrator** | `HealthcareAgentOrchestrator` | Chains all agents; handles graceful degradation; persists triage sessions; fires notifications |
| **Agent 1 – VoiceTriageAgent** | `VoiceTriageAgent` | Sanitises input, detects language (Unicode heuristic), applies Gujarati→English keyword pre-mapping, calls Granite for deep NLP extraction, merges and deduplicates symptoms |
| **Agent 2 – SeverityAgent** | `SeverityAgent` | Applies deterministic red-flag rules first (cannot be bypassed), then uses Granite for advisory classification, then applies conservative override rules (score ≥ 7 → minimum ORANGE; multiple symptoms → bump one level up) |
| **Agent 3 – TeleconsultAgent** | `TeleconsultAgent` | Rule-based specialisation recommendation (with paediatric age check), doctor discovery, availability slot generation (excluding already-booked slots), appointment booking with patient notifications |
| **Agent 4 – MedicineFollowUpAgent** | `MedicineFollowUpAgent` | Medicine stock alert scanning, stock quantity updates with threshold notifications, follow-up creation with ASHA worker notifications, due follow-up queries, Granite-powered follow-up summaries |

---

## IBM Technologies

- **IBM Granite** (`ibm/granite-3-8b-instruct`) via **IBM watsonx.ai** is used throughout the triage pipeline for:
  - **Symptom extraction** — converts free-form Gujarati/English patient descriptions into structured JSON with symptom list, duration, and normalised English text
  - **Severity reasoning** — classifies severity (GREEN/YELLOW/ORANGE/RED) with a 1–10 score, reasoning summary, and recommended action
  - **Patient-friendly explanation generation** — generates reassuring, jargon-free 3–4 sentence explanations in English with Gujarati-script key phrases for gu-language patients; always ends with a mandatory medical disclaimer
  - **Patient history summarisation** — generates concise 4–5 sentence summaries of a patient's last 10 triage sessions for ASHA workers preparing for home visits
  - **Follow-up visit checklist generation** — generates a 3–5 item practical checklist of what to assess and ask during a follow-up visit
  - **Medicine stock analysis** — analyses PHC stock data and generates prioritised restocking recommendations with seasonal pattern observations

- **IBM watsonx.ai** REST API (`/ml/v1/text/generation`) for Granite model hosting with IAM token-based authentication (token cached and auto-refreshed)

- **IBM Cloud** for production deployment:
  - IBM Container Registry for Docker image hosting
  - IBM Cloud Code Engine or IBM Kubernetes Service for application hosting
  - IBM Cloud IAM for API key management

### Safety Design of Granite Integration

All Granite responses are validated through Pydantic schemas (`_SymptomExtractionSchema`, `_SeverityClassificationSchema`) before use. If Granite returns malformed JSON, the service retries with a stricter prompt (temperature=0), and if that fails, falls back to a deterministic rule-based classifier. Emergency classification via `SeverityAgent` is always determined by the deterministic red-flag rule engine first — Granite output is strictly advisory and cannot downgrade a RED classification.

---

## Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| Frontend | React, Vite, TypeScript | React 18.2, Vite 5.1, TS 5.3 |
| UI Components | Lucide React, Recharts | lucide-react 0.344, recharts 2.12 |
| HTTP Client | Axios | 1.6.7 |
| Routing | React Router DOM | 6.22 |
| Backend | Python, FastAPI | Python 3.11, FastAPI 0.111 |
| ASGI Server | Uvicorn | 0.29 |
| ORM | SQLAlchemy | 2.0.30 |
| Migrations | Alembic | 1.13.1 |
| Auth | python-jose, passlib, bcrypt | JWT / bcrypt |
| Validation | Pydantic v2 | 2.7.1 |
| Database (dev) | SQLite | Built-in |
| Database (prod) | PostgreSQL | 15-alpine (Docker) |
| AI / LLM | IBM Granite | ibm/granite-3-8b-instruct |
| AI Platform | IBM watsonx.ai | REST API v1 |
| Containerisation | Docker, Docker Compose | Compose v3.9 |
| Web Server | nginx | alpine |
| Deployment | IBM Cloud Code Engine | — |

---

## Project Structure

```
swasthya-setu-ai/
├── docker-compose.yml          # Full-stack orchestration (db + backend + frontend)
├── .env.example                # Environment variable template
├── README.md
├── LICENSE
├── CONTRIBUTING.md
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini             # Database migration config
│   └── app/
│       ├── main.py             # FastAPI app factory, router registration, startup seeding
│       ├── config/
│       │   └── settings.py     # Pydantic-settings config (env var parsing, CORS, JWT)
│       ├── database/
│       │   ├── connection.py   # SQLAlchemy engine + SessionLocal
│       │   └── seed.py         # Demo data seeder (20 patients, 3 PHCs, 5 doctors, …)
│       ├── agents/
│       │   ├── orchestrator.py             # HealthcareAgentOrchestrator (triage pipeline)
│       │   ├── voice_triage_agent.py       # Agent 1: symptom extraction + language detection
│       │   ├── severity_agent.py           # Agent 2: deterministic red-flags + AI severity
│       │   ├── teleconsult_agent.py        # Agent 3: doctor discovery + appointment booking
│       │   └── medicine_followup_agent.py  # Agent 4: stock alerts + follow-up scheduling
│       ├── services/
│       │   ├── granite_service.py  # IBM watsonx.ai REST client + mock mode + IAM token cache
│       │   ├── auth_service.py     # JWT creation, password hashing (bcrypt)
│       │   └── speech_service.py   # Speech-to-text utility
│       ├── models/             # SQLAlchemy ORM models
│       │   ├── user.py         # User + UserRole enum (PATIENT, ASHA_WORKER, PHC_STAFF, ADMIN)
│       │   ├── patient.py      # Patient profile (village, district, known conditions, ASHA link)
│       │   ├── triage.py       # TriageSession (symptoms, severity, AI explanation, …)
│       │   ├── appointment.py  # Appointment (doctor, patient, status, consultation type)
│       │   ├── followup.py     # FollowUp (priority, status, assigned ASHA)
│       │   ├── medicine.py     # Medicine + MedicineStock (quantity, threshold, expiry)
│       │   ├── doctor.py       # Doctor + DoctorAvailability (slots, days, hours)
│       │   ├── asha_worker.py  # ASHAWorker (villages, PHC, user link)
│       │   ├── phc.py          # PHC (name, district, address, beds)
│       │   └── notification.py # Notification (type, read status, user link)
│       ├── schemas/            # Pydantic v2 request/response schemas
│       ├── routes/             # FastAPI route handlers
│       │   ├── auth.py         # POST /api/auth/login, /register  GET /api/auth/me
│       │   ├── triage.py       # POST /api/triage  GET /api/triage/{id}
│       │   ├── patients.py     # CRUD /api/patients
│       │   ├── doctors.py      # GET /api/doctors, /doctors/{id}/slots
│       │   ├── appointments.py # CRUD /api/appointments
│       │   ├── medicines.py    # GET /api/medicines, /medicine-stock  PATCH /medicine-stock/{id}
│       │   ├── followups.py    # CRUD /api/followups
│       │   ├── dashboard.py    # GET /api/dashboard/stats
│       │   ├── notifications.py # GET /api/notifications  PATCH /read
│       │   └── ai.py           # POST /api/ai/summarize-patient, /followup-summary, /stock-analysis
│       └── utils/
│           └── dependencies.py # get_db, get_current_user, require_roles
│
└── frontend/
    ├── Dockerfile
    ├── nginx.conf              # SPA routing + /api proxy to backend
    ├── package.json
    ├── vite.config.ts
    ├── tsconfig.json
    └── src/
        ├── App.tsx             # Root component, router setup
        ├── main.tsx            # React DOM entry
        ├── theme.ts            # Colour tokens and severity colour map
        ├── api/                # Axios API client modules
        ├── components/         # Shared UI components
        ├── contexts/           # React context providers (Auth, etc.)
        ├── hooks/              # Custom React hooks
        ├── i18n/               # Gujarati/English string maps
        ├── pages/              # Route-level page components
        └── types/              # TypeScript type definitions
```

---

## Quick Start (Local Development)

### Prerequisites

- Python 3.11+
- Node.js 20+
- Git

### Backend Setup

```bash
cd swasthya-setu-ai/backend

# Install dependencies
pip install -r requirements.txt

# Copy env template and configure
cp ../.env.example .env
# Edit .env — IBM credentials are optional; leave blank to use built-in mock mode

# Start the development server
python -m uvicorn app.main:app --reload
```

- **Backend URL:** http://localhost:8000
- **Interactive API docs:** http://localhost:8000/docs
- **ReDoc API docs:** http://localhost:8000/redoc
- **Health check:** http://localhost:8000/health

On first run with an empty database, demo data is automatically seeded (20 patients, 5 doctors, 3 PHCs, 15 medicines, 10 triage sessions). No manual setup required.

### Frontend Setup

```bash
cd swasthya-setu-ai/frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

- **Frontend URL:** http://localhost:5173

The Vite dev server is pre-configured to proxy `/api` requests to `http://localhost:8000`.

### Docker Compose (Full Stack)

The fastest way to run the complete application including PostgreSQL:

```bash
cd swasthya-setu-ai

# Copy env template (IBM credentials optional for demo)
cp .env.example .env

# Build and start all services
docker-compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:80 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| PostgreSQL | localhost:5432 |

To stop: `docker-compose down`
To stop and remove all data: `docker-compose down -v`

---

## Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `IBM_API_KEY` | IBM Cloud IAM API key for watsonx.ai | Production only | *(empty — mock mode)* |
| `IBM_PROJECT_ID` | IBM watsonx.ai project ID | Production only | *(empty — mock mode)* |
| `IBM_REGION` | IBM Cloud region | No | `us-south` |
| `IBM_GRANITE_MODEL_ID` | Granite model identifier | No | `ibm/granite-3-8b-instruct` |
| `DATABASE_URL` | SQLAlchemy database connection string | No | `sqlite:///./swasthyasetu.db` |
| `SECRET_KEY` | JWT signing secret (change in production!) | **Yes** | `dev-secret-key-change-in-production-please` |
| `ALGORITHM` | JWT signing algorithm | No | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT token expiry in minutes | No | `480` (8 hours) |
| `APP_NAME` | Application name shown in API docs | No | `SwasthyaSetu AI` |
| `DEVELOPMENT_MODE` | `true` = mock Granite responses; `false` = real IBM API calls | No | `true` |
| `CORS_ORIGINS` | JSON array of allowed CORS origins | No | `["http://localhost:3000","http://localhost:5173"]` |

---

## IBM Granite Configuration

When `DEVELOPMENT_MODE=true` (the default), the system uses a built-in rule-based mock that simulates Granite responses for all five tasks (symptom extraction, severity classification, patient explanation, history summarisation, follow-up summary, stock analysis). This allows you to develop, test, and demo the full application without IBM credentials.

To enable real IBM Granite calls, follow these steps:

### Step 1 — Create an IBM Cloud Account

Go to [cloud.ibm.com](https://cloud.ibm.com) and sign up for a free account if you don't have one.

### Step 2 — Enable IBM watsonx.ai

In the IBM Cloud catalogue, search for **watsonx.ai** and provision an instance. A Lite (free) tier is available for development.

### Step 3 — Create a watsonx.ai Project

1. Navigate to [dataplatform.cloud.ibm.com](https://dataplatform.cloud.ibm.com)
2. Click **New project** → **Create an empty project**
3. Copy the **Project ID** from the project settings page

### Step 4 — Create an API Key

1. In IBM Cloud, navigate to **Manage → Access (IAM) → API keys**
2. Click **Create an IBM Cloud API key**
3. Give it a name (e.g., `swasthyasetu-dev`) and copy the key immediately (it is only shown once)

### Step 5 — Set Environment Variables

```bash
# In swasthya-setu-ai/.env (or swasthya-setu-ai/backend/.env)
IBM_API_KEY=your-api-key-here
IBM_PROJECT_ID=your-project-id-here
IBM_REGION=us-south
IBM_GRANITE_MODEL_ID=ibm/granite-3-8b-instruct
DEVELOPMENT_MODE=false
```

### Step 6 — Restart the Backend

```bash
python -m uvicorn app.main:app --reload
```

You will see the following log line confirming production mode is active:

```
INFO [GraniteService] Production mode – IBM watsonx.ai region=us-south model=ibm/granite-3-8b-instruct
```

### IAM Token Caching

The `GraniteService` caches IAM bearer tokens and refreshes them automatically 60 seconds before expiry. All calls include full audit logging with timestamps. Granite calls time out at 30 seconds with automatic retry using a stricter prompt.

---

## IBM Cloud Deployment

### Option 1: IBM Cloud Code Engine (Recommended)

IBM Cloud Code Engine provides a fully managed serverless container platform — no Kubernetes expertise required.

```bash
# 1. Log in to IBM Cloud and target your resource group
ibmcloud login --apikey $IBM_API_KEY -r us-south
ibmcloud target -g Default

# 2. Log in to IBM Container Registry
ibmcloud cr login
ibmcloud cr namespace-add swasthyasetu

# 3. Build and push the backend image
docker build -t us.icr.io/swasthyasetu/swasthyasetu-backend:latest ./backend
docker push us.icr.io/swasthyasetu/swasthyasetu-backend:latest

# 4. Build and push the frontend image
docker build -t us.icr.io/swasthyasetu/swasthyasetu-frontend:latest ./frontend
docker push us.icr.io/swasthyasetu/swasthyasetu-frontend:latest

# 5. Create a Code Engine project
ibmcloud ce project create --name swasthyasetu

# 6. Deploy the backend application
ibmcloud ce application create \
  --name swasthyasetu-backend \
  --image us.icr.io/swasthyasetu/swasthyasetu-backend:latest \
  --env IBM_API_KEY=$IBM_API_KEY \
  --env IBM_PROJECT_ID=$IBM_PROJECT_ID \
  --env IBM_REGION=us-south \
  --env IBM_GRANITE_MODEL_ID=ibm/granite-3-8b-instruct \
  --env DATABASE_URL=$DATABASE_URL \
  --env SECRET_KEY=$SECRET_KEY \
  --env DEVELOPMENT_MODE=false \
  --port 8000 \
  --min-scale 1 \
  --max-scale 5

# 7. Get the backend URL
ibmcloud ce application get --name swasthyasetu-backend --output url

# 8. Deploy the frontend application
ibmcloud ce application create \
  --name swasthyasetu-frontend \
  --image us.icr.io/swasthyasetu/swasthyasetu-frontend:latest \
  --port 80 \
  --min-scale 1
```

For the production database, provision an **IBM Cloud Databases for PostgreSQL** instance and use its connection string as `DATABASE_URL`.

### Option 2: IBM Kubernetes Service

For production workloads requiring more control, deploy to IBM Kubernetes Service (IKS):

```bash
# 1. Create an IKS cluster (free tier available)
ibmcloud ks cluster create classic --name swasthyasetu-cluster --zone dal10 --flavor free

# 2. Configure kubectl
ibmcloud ks cluster config --cluster swasthyasetu-cluster

# 3. Apply Kubernetes manifests (create deployment.yaml and service.yaml
#    referencing the container images pushed to IBM Container Registry above)
kubectl apply -f k8s/

# 4. Expose the frontend via LoadBalancer
kubectl expose deployment swasthyasetu-frontend --type=LoadBalancer --port=80
```

---

## Demo Accounts

All demo accounts use password `Demo@1234`. Data is automatically seeded on first startup.

| Role | Email | Password | Access Level |
|------|-------|----------|-------------|
| Patient | patient@demo.com | Demo@1234 | Personal health check, appointment booking, own triage history |
| ASHA Worker | asha@demo.com | Demo@1234 | Patient management (Waghai villages), follow-up dashboard, Granite patient summaries |
| ASHA Worker 2 | asha2@demo.com | Demo@1234 | Patient management (Narmada villages) |
| ASHA Worker 3 | asha3@demo.com | Demo@1234 | Patient management (Chhota Udepur villages) |
| PHC Staff | phc@demo.com | Demo@1234 | Full PHC dashboard, medicine inventory, appointment management, stock analysis |
| Admin | admin@demo.com | Demo@1234 | All features, cross-PHC data, system-wide notifications |

### Seeded Data Overview

| Entity | Count | Notes |
|--------|-------|-------|
| PHCs | 3 | Waghai (The Dangs), Nandod (Narmada), Chhota Udepur |
| Doctors | 5 | General Physician, Paediatrician, Internal Medicine, Dermatology, Gynaecology |
| ASHA Workers | 3 | One per PHC district |
| Patients | 20 | Spread across 9 villages in 3 districts |
| Triage Sessions | 10 | Mix of GREEN/YELLOW/ORANGE/RED cases including cardiac and obstetric emergencies |
| Appointments | 8 | Mix of completed and upcoming |
| Follow-Ups | 10 | Mix of pending, completed, missed, and rescheduled |
| Medicines | 15 | Essential PHC medicines including ORS, paracetamol, antibiotics, antimalarials |
| Medicine Stock | 24 entries | Several LOW STOCK and OUT OF STOCK entries pre-configured for demo alerts |

---

## Demo Scenarios

### Scenario 1: Gujarati Patient Triage (YELLOW)

1. Log in as `patient@demo.com`
2. Click **Start Health Check**
3. Select language: **ગુજરાતી**
4. Type: `Mane be divas thi taav che, mathu dukhe che ane khasi pan che`
5. Click **Analyze Symptoms**
6. The VoiceTriageAgent detects Gujarati keywords: **Fever**, **Headache**, **Cough** (2 days)
7. SeverityAgent classifies: **YELLOW** (moderate)
8. Granite generates a patient-friendly explanation with Gujarati key phrases
9. Book a teleconsultation with **Dr. Priya Shah** (General Physician)
10. The appointment and a follow-up visit appear in the ASHA worker's dashboard

---

### Scenario 2: Emergency RED Case (Cardiac)

1. Log in as `asha@demo.com`
2. Select patient **Kantibhai Vasava** (known Hypertension + Diabetes)
3. Start triage; type: `Chest pain, difficulty breathing, left arm pain since morning. Sweating a lot.`
4. SeverityAgent immediately triggers the **chest pain** red-flag rule
5. System returns **RED** instantly — the AI explanation step is skipped entirely
6. Emergency screen displays:
   - 🚨 **Call 108 immediately**
   - Do not give anything by mouth
   - Rush to nearest hospital with cardiac care
7. An emergency notification is pushed to the ASHA worker's dashboard
8. No AI treatment suggestions are shown (safety constraint)

---

### Scenario 3: Medicine Stock Alert

1. Log in as `phc@demo.com`
2. Navigate to **Medicine Inventory**
3. Dashboard alert card shows: **ORS Sachets** (OUT OF STOCK), **Amoxicillin 500mg** (LOW — 15 remaining, threshold 30), **Cetirizine 10mg** (OUT OF STOCK)
4. Click **AI Stock Analysis** for Waghai PHC
5. Granite generates a prioritised restocking recommendation
6. Click **Request Restock** on any out-of-stock item

---

### Scenario 4: ASHA Worker Pre-Visit Summary

1. Log in as `asha@demo.com`
2. Navigate to **Patients** → select **Bhagvanbhai Tadvi** (Asthma, Arthritis)
3. Click **Generate AI Summary**
4. Granite produces a concise 4–5 sentence summary highlighting the recent asthma exacerbation, inhaler compliance concern, and recommended monitoring actions
5. The ASHA worker reads the summary before the home visit

---

### Scenario 5: Obstetric Emergency (RED)

1. Log in as `asha3@demo.com`
2. Select patient **Parvati Vasava** (32F, known Anaemia + Pregnancy)
3. Start triage; type: `9 months pregnant. Severe abdominal pain since 1 hour, bleeding.`
4. SeverityAgent triggers **vaginal bleeding** + severe abdominal pain → **RED**
5. Emergency screen: Call 108, lie on left side, do not eat or drink
6. An URGENT follow-up is automatically created for 5 days post-discharge

---

## API Documentation

Interactive Swagger UI is available at **http://localhost:8000/docs** and ReDoc at **http://localhost:8000/redoc** when the backend is running.

### Key Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|--------------|
| `GET` | `/health` | Health check — returns app name and version | No |
| `POST` | `/api/auth/login` | Login with email + password; returns JWT token | No |
| `POST` | `/api/auth/register` | Register a new user account | No |
| `GET` | `/api/auth/me` | Get current user profile | Yes |
| `POST` | `/api/triage` | Run full AI triage pipeline for a patient | Yes |
| `GET` | `/api/triage/patient/{patient_id}` | Get all triage sessions for a patient | Yes |
| `GET` | `/api/triage/{triage_id}` | Get a specific triage session | Yes |
| `GET` | `/api/patients` | List all patients | Yes |
| `POST` | `/api/patients` | Register a new patient | Yes |
| `GET` | `/api/patients/{id}` | Get patient profile | Yes |
| `GET` | `/api/doctors` | List all available doctors | Yes |
| `GET` | `/api/doctors/{id}/slots` | Get available appointment slots for a doctor on a date | Yes |
| `POST` | `/api/appointments` | Book an appointment | Yes |
| `GET` | `/api/appointments` | List appointments (filter by patient, doctor, status, date) | Yes |
| `PATCH` | `/api/appointments/{id}/status` | Update appointment status | Yes |
| `GET` | `/api/medicines` | List all medicines | Yes |
| `GET` | `/api/medicine-stock` | Get stock levels (filter by PHC) | Yes |
| `PATCH` | `/api/medicine-stock/{id}` | Update medicine stock quantity | Yes |
| `POST` | `/api/medicine-stock/restock-request` | Submit a restock request | Yes |
| `GET` | `/api/followups` | List follow-ups (filter by ASHA, patient, status) | Yes |
| `POST` | `/api/followups` | Create a new follow-up | Yes |
| `PATCH` | `/api/followups/{id}` | Update follow-up status or notes | Yes |
| `GET` | `/api/dashboard/stats` | Aggregated dashboard statistics | Yes |
| `GET` | `/api/notifications` | Get notifications for current user | Yes |
| `PATCH` | `/api/notifications/{id}/read` | Mark notification as read | Yes |
| `POST` | `/api/ai/summarize-patient` | AI-generated patient history summary (ASHA/PHC/Admin) | Yes |
| `POST` | `/api/ai/followup-summary` | AI-generated follow-up visit checklist | Yes |
| `POST` | `/api/ai/stock-analysis` | AI-powered medicine stock analysis for a PHC | Yes |

All protected endpoints require a Bearer token in the `Authorization` header:
```
Authorization: Bearer <access_token>
```

---

## Safety & Responsible AI

SwasthyaSetu AI is built with healthcare safety as a primary architectural constraint. The following principles are enforced at the code level, not just in documentation:

| Principle | Implementation |
|-----------|---------------|
| **No diagnosis claims** | Every triage result screen and AI explanation ends with: *"This is a preliminary assessment only and does not replace a qualified medical professional."* This disclaimer is appended in `orchestrator.py` and cannot be removed by Granite output. |
| **Deterministic red-flag rules** | `SeverityAgent` checks 30+ emergency symptoms (chest pain, breathing difficulty, unconsciousness, seizure, snake bite, severe bleeding, obstetric emergencies) against a hardcoded rule set **before** any AI call. A RED classification triggered by this layer cannot be downgraded. |
| **Emergency fast-path** | When severity is RED, the orchestrator immediately returns an emergency response — Granite's patient explanation step is completely skipped. The screen shows emergency instructions only, not AI suggestions. |
| **Conservative escalation** | When uncertain (severity score 5–6 with 3+ concurrent symptoms), the system bumps severity up one level rather than downgrading. |
| **No prescriptions** | The system never recommends specific medications, dosages, or drug names in AI-generated output. Medicine information shown in the inventory is for PHC staff stock management only. |
| **Prompt injection protection** | All user inputs are sanitised (`_sanitize_input`) — HTML tags stripped, null bytes removed, length capped at 2,000 characters — before being included in Granite prompts. |
| **Output validation** | All Granite JSON responses are validated with Pydantic schemas (`_SymptomExtractionSchema`, `_SeverityClassificationSchema`) before any field is used. Malformed responses fall back to rule-based logic. |
| **Audit logging** | Every Granite API call is logged with timestamp, endpoint, token count, and temperature. All agent decisions (red-flag triggers, severity overrides, follow-up creation) are logged at INFO/WARNING level. |
| **Role-based access** | Sensitive AI endpoints (`/api/ai/*`) are restricted to ASHA Worker, PHC Staff, and Admin roles. Patients cannot directly access AI summary endpoints. |

---

## Future Improvements

- **SMS-based triage for feature phones** — via Twilio or Kaleyra, enabling triage without a smartphone or internet connection
- **True tribal dialect support** — dedicated speech and NLP models for Bhili, Gamit, and Kokna dialects spoken in The Dangs and surrounding areas
- **Government HMIS integration** — bidirectional data sync with the national Health Management Information System (HMIS)
- **Offline PWA mode** — service worker caching for areas with poor or no mobile connectivity; sync when connection resumes
- **ASHA worker mobile app** — dedicated React Native application optimised for low-end Android devices and patchy connectivity
- **Ayushman Bharat digital health records** — integration with the national ABHA (Ayushman Bharat Health Account) system for portable patient records
- **Automated follow-up SMS reminders** — 24-hour and same-day SMS reminders to patients and ASHA workers for scheduled follow-ups
- **Multi-PHC medicine supply chain optimisation** — district-level demand forecasting and inter-PHC stock transfer recommendations using historical triage and seasonal disease patterns
- **Voice input** — native browser Web Speech API integration for hands-free triage in field conditions
- **Wearable device integration** — basic vitals ingestion (temperature, SpO2, heart rate) from low-cost IoT devices

---

## License

MIT License — see [LICENSE](./LICENSE) file.

---

## Acknowledgements

- **IBM watsonx.ai** and the **IBM Granite** team for providing the LLM platform
- **Gujarat Hackathon 2026** organisers for the Challenge 19 problem statement
- **ASHA workers** across The Dangs, Narmada, and Chhota Udepur whose daily fieldwork inspired this system
- The open-source communities behind FastAPI, React, SQLAlchemy, and Pydantic

---

*Built for Gujarat Hackathon 2026 | Challenge 19 | Powered by IBM Granite*
