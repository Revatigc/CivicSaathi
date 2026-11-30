# CivicSaathi

**Your voice. Your community. Your responsibility.**

CivicSaathi is a mobile-first civic awareness and reporting prototype for India. People can describe a local issue by voice or text, review its suggested category, add a landmark, approve a report, and track its reference. Reports are stored in a local prototype database; they are **not sent to government authorities**.

## Website previews

The following screens are included in this repository as SVG previews.

### 1. Community dashboard

![CivicSaathi home dashboard preview](docs/screenshots/01-dashboard.svg)

### 2. Speak and report

![CivicSaathi voice and text reporting preview](docs/screenshots/02-speak-and-report.svg)

### 3. Complaint review and confirmation

![CivicSaathi report review preview](docs/screenshots/03-confirm-report.svg)

### 4. My reports

![CivicSaathi report tracking preview](docs/screenshots/04-my-reports.svg)

### 5. Community watch

![CivicSaathi community analytics preview](docs/screenshots/05-community-watch.svg)

## Run with Docker

Requirements: Docker Desktop with Docker Compose enabled.

```powershell
cd civicsaathi
docker compose up --build
```

Open:

- Website: <http://localhost:3001>
- Backend API documentation: <http://localhost:8001/docs>
- Backend health check: <http://localhost:8001/api/health>

Keep the PowerShell window running while using the site. Press `Ctrl+C` in that window to stop the containers. The frontend is exposed on host port 3001 and the backend on host port 8001; the backend listens on port 8000 inside Docker. SQLite data persists in the `civic_data` Docker volume. The project does not require paid APIs, API keys, or a `.env` file to start.

If you are cloning a GitHub repository, replace `YOUR_GITHUB_REPOSITORY_URL` with its real URL:

```sh
git clone YOUR_GITHUB_REPOSITORY_URL
cd civicsaathi
docker compose up --build
```

## Run locally without Docker

Use Python 3.12+ and Node.js 22+.

Start the backend in one terminal:

```powershell
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Start the frontend in a second terminal:

```powershell
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 3001
```

For local development, the frontend uses `http://localhost:8001/api` by default. If the backend is running directly on port 8000, update the API URL in `frontend/src/App.tsx` to `http://localhost:8000/api` first. The backend allows the frontend origin at `http://localhost:3001` and stores its SQLite database under `backend/data`.

## Product journey

```mermaid
flowchart TD
    A[Choose language] --> B[Describe issue by voice or text]
    B --> C[Classify issue category]
    C --> D{Issue description clear?}
    D -- No --> E[Ask user to clarify or edit]
    E --> B
    D -- Yes --> F[Collect location or landmark]
    F --> G[Show complaint summary]
    G --> H{User confirms?}
    H -- Edit --> F
    H -- Cancel --> I[Keep draft on screen]
    H -- Confirm --> J[Save report in SQLite]
    J --> K[Return unique report reference]
    K --> L[Track report in My Reports]
```

## Report submission sequence

```mermaid
sequenceDiagram
    actor Citizen
    participant UI as React frontend
    participant API as FastAPI backend
    participant DB as SQLite database
    Citizen->>UI: Enter or dictate issue
    UI->>API: POST /api/classify
    API-->>UI: Category and suggested follow-up
    Citizen->>UI: Add location and review summary
    UI-->>Citizen: Request explicit confirmation
    Citizen->>UI: Confirm submission
    UI->>API: POST /api/reports
    API->>DB: Validate and persist report + event
    DB-->>API: Saved report
    API-->>UI: Report ID, status and date
    UI-->>Citizen: Show reference and tracking status
```

## System architecture

```mermaid
flowchart LR
    Browser[Browser on phone or desktop]
    subgraph Compose[Docker Compose]
      Frontend[React + TypeScript + Vite build served by Nginx\nHost port 3001]
      Backend[FastAPI + Pydantic + SQLAlchemy\nContainer port 8000]
      Data[(SQLite file\nPersistent civic_data volume)]
    end
    Browser -->|Website :3001| Frontend
    Browser -->|REST API :8001| Backend
    Backend --> Data
    Browser -. Web Speech API and SpeechSynthesis .-> Speech[Browser voice services]
```

## Data model

```mermaid
erDiagram
    REPORT ||--o{ REPORT_EVENT : records
    REPORT {
      string id PK
      string category
      string description
      string location
      string language
      string status
      datetime created_at
    }
    REPORT_EVENT {
      integer id PK
      string report_id FK
      string status
      string note
      datetime created_at
    }
```

## Report status lifecycle

```mermaid
stateDiagram-v2
    [*] --> Draft: Citizen starts report
    Draft --> Submitted: Citizen confirms
    Submitted --> UnderReview: Prototype status update
    UnderReview --> Resolved: Verified status update
    Submitted --> Resolved: Verified status update
```

Status changes in this prototype are for demonstration and tracking only. They do not prove that an external authority received or resolved the issue.

## Main features

- Voice and typed issue reporting with browser speech recognition and speech playback.
- Kannada, Hindi, English, Tamil, and Telugu language choices.
- Keyword-based issue categorisation with a user-editable category.
- Landmark entry and optional browser geolocation.
- Complaint review and explicit user confirmation before saving.
- SQLite report storage, unique reference IDs, report history, search, and status filters.
- Community watch analytics, awareness cards, responsive navigation, and demonstration reports.
- FastAPI routes documented in Swagger UI.
- Dockerfiles, Docker Compose, persistent database volume, `.env.example`, and pytest workflow tests.

## API routes

| Method | Route | Purpose |
|---|---|---|
| `GET` | `/api/health` | Service health check |
| `POST` | `/api/classify` | Suggest an issue category |
| `POST` | `/api/reports` | Save a confirmed report |
| `GET` | `/api/reports` | List reports |
| `GET` | `/api/reports/{id}` | Fetch a report |
| `PATCH` | `/api/reports/{id}/status` | Update prototype status and event history |
| `GET` | `/api/analytics` | Get community report statistics |
| `GET` | `/api/awareness` | Get civic awareness content |

## Project layout

```text
civicsaathi/
├── backend/
│   ├── app/                 # FastAPI routes, models, schemas, database
│   └── tests/               # API workflow tests
├── frontend/
│   └── src/                 # React application, components, translations
├── docs/
│   └── screenshots/         # Five website preview images (SVG)
├── docker-compose.yml
├── .env.example
└── README.md
```

## Known limitations

- Browser speech recognition support, microphone permissions, language coverage, and network requirements vary by browser and device. Typed reporting is available as a fallback.
- The classifier is a local keyword baseline, not a general-purpose AI model or authoritative decision-maker.
- Translation coverage and accent recognition can be expanded with reviewed translations and suitable speech services.
- Reports are saved only in this prototype. There is no government-authority integration, identity system, or independently verified resolution process.
- Community demonstration records are sample data, not official records. Clearing the `civic_data` Docker volume removes saved report data.
