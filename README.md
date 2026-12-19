<div align="center">

# 🚑 RoadAid

### Explainable Trauma-Capability Routing & Crash Response Coordination

**Right hospital. Right response. Better coordination.**

*From crash report to the appropriate trauma facility, with every routing decision explained.*

📍 **NH-765 Hyderabad–Srisailam Corridor · Telangana, India**
🏆 **IIT Madras Road Safety Hackathon 2027 — Project Submission**

![Tests](https://img.shields.io/badge/backend%20tests-111%20passing-brightgreen)
![Status](https://img.shields.io/badge/status-hackathon%20prototype-orange)
![Portals](https://img.shields.io/badge/portals-3-blue)
![Languages](https://img.shields.io/badge/reporting-EN%20%7C%20HI%20%7C%20TE-8A2BE2)

[The Problem](#the-problem) · [Our Solution](#our-solution) · [Portals](#application-portals) · [Quick Start](#quick-start) · [Routing Engine](#trauma-capability-routing-engine) · [Benchmark](#benchmark-honest-reading) · [Limitations](#limitations)

</div>

---

## Overview

When a road accident happens, the **nearest hospital is not always the right one**. A facility may be close yet lack the capabilities, free beds or operational status needed for the patient's injuries, and that means a delay and a second transfer.

RoadAid explores a more informed approach for the **NH-765 corridor** (Hyderabad ORR Exit 14 → Tukkuguda → Kadthal → Amangal → Veldanda → Kalwakurthy → Achampet → Mannanur → Srisailam). It combines:

- 📝 **Incident reporting** with patient observations and location
- 🏥 **Capability-aware hospital routing** that checks suitability before distance
- 💡 **Explainable recommendations** built on explicit rules, not a black box
- ✅ **Dispatcher approval** before any assignment is created
- 🔄 **Hospital-side coordination** with accept/divert and live updates

> **Our objective:** help coordinate the *right* hospital response instead of relying on geographical proximity alone.

> **⚠️ Project scope.** RoadAid is a research and hackathon prototype. It is **not** a certified emergency dispatch system, not a clinical decision-support system, and not a replacement for professional emergency services. Hospital categories are *"Prototype trauma-capability categories assigned from published infrastructure criteria, pending official verification."*

<details>
<summary><b>🛠️ Technology stack</b></summary>

<br>

**Frontend**

![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6%2B-F7DF1E?logo=javascript&logoColor=black)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-4-06B6D4?logo=tailwindcss&logoColor=white)
![React Router](https://img.shields.io/badge/React_Router-7-CA4245?logo=reactrouter&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet-Maps-199900?logo=leaflet&logoColor=white)

**Backend & database**

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-Validation-E92063)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-D71F00)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)

**Real-time, testing & tools**

![WebSockets](https://img.shields.io/badge/WebSockets-Real--Time-010101)
![Pytest](https://img.shields.io/badge/Pytest-Testing-0A9EDC?logo=pytest&logoColor=white)
![HTTPX](https://img.shields.io/badge/HTTPX-API_Testing-3776AB)
![Git](https://img.shields.io/badge/Git-Version_Control-F05032?logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-Repository-181717?logo=github&logoColor=white)

</details>

---
## 🚨 The Problem
---

## 🖥️ Application Screenshots

RoadAid provides three dedicated portals for the people involved in the crash-response coordination workflow.

### 1. Reporter Portal

Submit accident reports, capture incident locations, and provide patient observations through a multilingual reporting interface.

<img width="100%" alt="RoadAid Reporter Portal" src="https://github.com/user-attachments/assets/1e20f66b-3217-415f-af26-c09c6900ef95" />

### 2. Dispatcher Portal

Monitor incoming incidents, visualize their locations, inspect hospital recommendations, and approve dispatch decisions.

<img width="100%" alt="RoadAid Dispatcher Portal" src="https://github.com/user-attachments/assets/ea70fcbb-42e0-4373-a238-d853d064d3ea" />

### 3. Hospital Portal

View assigned emergency cases and respond to incoming assignments by accepting or diverting them.

<img width="100%" alt="RoadAid Hospital Portal" src="https://github.com/user-attachments/assets/8157a172-ed2c-4033-b812-e8953ed7fe80" />

---

## 📑 Table of Contents

1. [The Problem](#-the-problem)
2. [Why We Selected One Highway](#-why-we-selected-one-highway)
3. [Our Solution](#-our-solution)
4. [Core Features](#-core-features)
5. [How RoadAid Works](#-how-roadaid-works)
6. [NH-765 Corridor & Hospital Research](#-nh-765-corridor--hospital-research)
7. [System Architecture](#-system-architecture)
8. [Technology Stack](#-technology-stack)
9. [Routing Methodology](#-routing-methodology)
10. [Benchmark & Evaluation](#-benchmark--evaluation)
11. [Project Structure](#-project-structure)
12. [Getting Started](#-getting-started)
13. [API Overview](#-api-overview)
14. [Testing & Validation](#-testing--validation)
15. [Data Integrity & Safety](#-data-integrity--safety)
16. [Limitations](#-limitations)
17. [Future Improvements](#-future-improvements)
18. [Contributing](#-contributing)

---

## 🚨 The Problem

In highway accidents, reaching a hospital quickly is important. However, reaching the nearest hospital does not necessarily mean receiving appropriate care.

Consider a scenario:

A serious road accident occurs on a highway. The nearest hospital may have basic emergency facilities but may not have the capabilities required by the patient's condition.

The patient might first be taken to that hospital and then transferred to another facility capable of providing the required care.

This can introduce additional delays and complicate emergency coordination.

### Key challenges

- **Nearest does not always mean appropriate:** Geographical proximity alone cannot determine whether a hospital can handle a particular emergency.
- **Limited hospital readiness information:** Dispatchers may not have reliable information about emergency availability and capabilities.
- **Unnecessary secondary transfers:** Patients may need to be redirected after reaching an unsuitable facility.
- **Fragmented communication:** Reporters, dispatchers, and hospitals need a coordinated communication workflow.
- **Incomplete incident information:** Initial accident reports may contain uncertain or missing patient observations.

RoadAid explores how these challenges can be addressed through explainable routing decisions and coordinated response workflows.

---

## 🛣️ Why We Selected One Highway

RoadAid deliberately focuses on **NH-765, the Hyderabad–Srisailam highway corridor in Telangana**, instead of attempting to cover multiple highways.

This is a deliberate research and engineering decision, not a permanent limitation of the platform.

### Why not multiple highways initially?

A multi-highway solution would require collecting, organizing, and validating hospital information across a much larger geographical area.

It would also increase the complexity of:

- Researching hospital identities and locations.
- Understanding healthcare-facility distribution.
- Assessing the availability of relevant medical capabilities.
- Establishing consistent geographical assumptions.
- Developing repeatable routing scenarios.
- Evaluating routing decisions meaningfully.

Attempting to cover multiple highways before establishing a reliable foundation could result in a broader but less thoroughly researched prototype.

### Why NH-765?

The Hyderabad–Srisailam corridor connects Hyderabad with several towns and settlements, including:

**Hyderabad → Tukkuguda → Kadthal → Amangal → Veldanda → Kalwakurthy → Achampet → Mannanur → Srisailam**

This corridor provides a meaningful geographical study area for examining hospital accessibility across different settlements rather than focusing exclusively on an urban environment.

### What does focusing on one highway allow us to achieve?

1. **Focused geographical research:** Study hospital identities, addresses, and locations associated with a defined corridor.
2. **Better understanding of hospital distribution:** Examine how healthcare facilities are distributed across different sections of the highway.
3. **Capability-aware routing development:** Explore how medical capabilities, emergency readiness, and estimated travel time influence routing recommendations.
4. **Consistent evaluation:** Develop repeatable synthetic crash scenarios within a defined study area.
5. **A manageable and extensible architecture:** Establish the core routing and coordination system before expanding to additional highways.

Our objective is not to cover more roads immediately. It is to build a more reliable and explainable emergency-routing system, starting with one clearly defined highway corridor.

---

## 💡 Our Solution

RoadAid introduces an explainable, capability-aware routing and crash-response coordination workflow.

The system accepts accident reports, evaluates hospital candidates, generates routing recommendations, and allows a dispatcher to approve the proposed response.

The assigned hospital can subsequently review the case and communicate its decision to the dispatcher.

### Three interconnected portals

| Portal | Primary responsibility |
|---|---|
| Reporter Portal | Accident reporting and patient observations |
| Dispatcher Portal | Incident monitoring, routing evaluation, and dispatch approval |
| Hospital Portal | Incoming case management and hospital response |

The three portals work together to provide a coordinated incident-response workflow.

---

## ✨ Core Features

| Feature | Description |
|---|---|
| Incident Reporting | Structured accident reporting with location and patient observations. |
| Multilingual Input | English, Hindi, and Telugu input workflows. |
| Capability-Aware Routing | Evaluates hospital suitability instead of relying only on distance. |
| Stabilization-First Routing | Considers an intermediate stabilization facility when appropriate. |
| Direct Definitive Routing | Recommends direct routing to a suitable definitive-care facility when appropriate. |
| Explainable Recommendations | Provides routing decisions and associated reasoning. |
| Dispatcher Approval | Requires explicit human approval before creating dispatch assignments. |
| Hospital Case Management | Hospitals can accept or divert assigned cases. |
| Real-Time Coordination | WebSocket updates connect dispatcher and hospital workflows. |
| Duplicate Incident Handling | Groups potentially duplicate reports while preserving conflicting observations. |
| Audit Logging | Records important hospital case decisions. |
| Synthetic Benchmarking | Compares routing behavior against baseline strategies. |

---

## ⚙️ How RoadAid Works

RoadAid follows a three-stage routing pipeline:

**Filter → Trigger → Rank**

The complete coordination workflow is:

```text
             Accident Occurs
                    |
                    v
             Incident Reporting
                    |
                    v
          +---------------------+
          |   FILTER            |
          |                     |
          | Remove unsuitable   |
          | hospital candidates |
          +---------------------+
                    |
                    v
          +---------------------+
          |   TRIGGER           |
          |                     |
          | Evaluate escalation |
          | requirements        |
          +---------------------+
                    |
                    v
          +---------------------+
          |   RANK              |
          |                     |
          | Evaluate eligible   |
          | hospital candidates |
          +---------------------+
                    |
                    v
          Routing Recommendation
                    |
                    v
           Dispatcher Review
                    |
                    v
           Explicit Approval
                    |
                    v
           Hospital Assignment
                    |
                    v
          Hospital Accepts /
               Diverts
                    |
                    v
          Real-Time Status Update
```

### 1. Incident Reporting

The reporter submits incident information, including:

- Accident location.
- Patient count.
- Consciousness observation.
- Breathing observation.
- Heavy bleeding observation.
- Suspected head injury.
- Additional incident description.

Observations support three states:

- `True`
- `False`
- `Unknown`

Unknown information is preserved rather than silently treated as a confirmed observation.

### 2. Hospital Filtering

The routing engine evaluates hospital candidates against incident requirements.

Candidates may be excluded because of:

- No available emergency beds.
- Active diversion status.
- Missing required capabilities.
- Insufficiently fresh information for a definitive routing decision.

### 3. Trigger Evaluation

The system determines whether escalation is needed based on the incident observations and the availability of suitable hospital candidates.

For example, unconfirmed breathing status is handled conservatively during trigger evaluation and produces a review flag. The original observation remains `Unknown`.

### 4. Hospital Ranking

Eligible candidates are evaluated using factors such as:

- Estimated travel time.
- Medical capability.
- Emergency availability.
- Information freshness.
- Readiness-related penalties.

The engine produces an explainable routing recommendation.

### 5. Dispatcher Approval

A dispatcher reviews the recommendation and explicitly approves the proposed dispatch.

No dispatch assignment is created merely because the routing engine generated a recommendation.

### 6. Hospital Coordination

Following approval, the assigned hospital receives the case through its portal.

The hospital can accept or divert the assignment. Its decision is persisted and communicated to the dispatcher through real-time updates.

---

## 📍 NH-765 Corridor & Hospital Research

NH-765 is the real-world geographical study area selected for the RoadAid prototype.

We researched approximately **18 hospital candidates** associated with the corridor using publicly available government and healthcare registry information.

### Geographical coverage

The study considers facilities associated with the corridor and surrounding settlements:

- Hyderabad
- Tukkuguda
- Kadthal
- Amangal
- Veldanda
- Kalwakurthy
- Achampet
- Mannanur
- Srisailam

### Data sources

Hospital identity and location research uses publicly available information from sources including:

- Telangana Clinical Establishments Registry.
- Government hospital listings.
- Nagarkurnool District information.
- Telangana Vaidya Vidhana Parishad (TVVP) records.
- National Highways Authority of India (NHAI) information for highway identification and corridor context.

### Understanding our data

RoadAid explicitly separates real-world geographical research from synthetic demonstration data.

| Dataset | Nature |
|---|---|
| NH-765 corridor | Real-world geographical study area |
| Hospital identities and addresses | Researched using public sources |
| Hospital coordinates | Research data with varying verification confidence |
| Trauma capability classifications | Prototype classifications, not official certifications |
| Hospital readiness and availability | Simulated demonstration telemetry |
| Emergency beds and ER capacity | Simulated demonstration values |
| Crash scenarios used for benchmarking | Synthetic data |

**Important:** Public hospital registration or identity information does not automatically establish trauma-care capability or real-time emergency readiness.

The prototype treats hospital identity, location, medical capability, and operational readiness as separate attributes.

The classifications `LEVEL_I`, `LEVEL_II`, `LEVEL_III`, and `UNDESIGNATED_FACILITY` are internal prototype classifications. They must not be interpreted as official trauma-centre certifications.

---

## 🏗️ System Architecture

RoadAid uses a modular frontend and backend architecture.

```text
                 +----------------------+
                 |    Reporter Portal   |
                 +----------+-----------+
                            |
                            v
                 +----------------------+
                 |      FastAPI         |
                 |      Backend         |
                 +----------+-----------+
                            |
             +--------------+--------------+
             |              |              |
             v              v              v
        +---------+    +---------+    +---------+
        | Incident|    | Routing |    | Hospital|
        | API     |    | Engine  |    | API     |
        +---------+    +---------+    +---------+
                            |
                            v
                 +----------------------+
                 |  Filter -> Trigger   |
                 |       -> Rank        |
                 +----------+-----------+
                            |
                            v
                 +----------------------+
                 |   SQLite Database    |
                 +----------------------+

          +----------------+  +----------------+
          | Dispatcher     |  | Hospital       |
          | Portal         |  | Portal         |
          +--------+-------+  +--------+-------+
                   |                   |
                   +---------+---------+
                             |
                             v
                      WebSocket Updates
```

### Backend responsibilities

- Incident management.
- Hospital information management.
- Routing evaluation.
- Dispatch approval.
- Hospital case management.
- Database persistence.
- Audit logging.
- Real-time event broadcasting.
- Benchmark evaluation.

### Frontend responsibilities

- Reporter-facing incident intake.
- Dispatcher incident and hospital monitoring.
- Map-based incident visualization.
- Explainable routing recommendations.
- Hospital case management.
- Real-time status updates.

### Database

SQLite stores persistent application data, including incident records, hospital records, dispatch approvals, hospital cases, and audit logs.

---

## 🧰 Technology Stack

### Frontend

| Technology | Purpose |
|---|---|
| React 19 | Component-based user interface |
| Vite 8 | Development server and build tooling |
| JavaScript | Application logic |
| Tailwind CSS 4 | Styling and responsive layouts |
| React Router 7 | Application routing |
| Leaflet | Interactive maps |
| React Leaflet | React integration for Leaflet |
| Lucide React | Interface icons |

### Backend

| Technology | Purpose |
|---|---|
| Python 3.11 | Backend development |
| FastAPI | REST API framework |
| Pydantic | Request and response validation |
| SQLAlchemy | Database interaction |
| SQLite | Persistent prototype database |
| WebSockets | Real-time communication |
| Pytest | Automated testing |
| HTTPX | API testing |

### Language Input

- BHASHINI adapter.
- Web Speech API.
- Manual text fallback.
- English, Hindi, and Telugu workflows.

---

## 🧠 Routing Methodology

RoadAid uses capability-aware decision-making rather than selecting a hospital solely based on geographical distance.

### Hospital eligibility

Hospital eligibility depends on incident requirements and the available hospital information.

The routing engine considers:

- Required medical capabilities.
- Emergency availability.
- Diversion status.
- Information freshness.
- Estimated travel time.

### Routing outcomes

| Decision | Meaning |
|---|---|
| Direct Definitive | Recommend direct routing to a suitable definitive-care facility. |
| Stabilize First | Recommend an appropriate stabilization facility before definitive care. |
| Direct Bypass Fallback | Consider direct definitive routing when a suitable closer stabilization option is unavailable. |
| Unresolved | No sufficiently supported routing recommendation is available. |

### Information freshness

Hospital information can become outdated.

RoadAid applies freshness-related rules and penalties so that older information does not receive the same confidence as fresh information.

The prototype uses an eight-hour hard staleness cutoff for relevant routing information. Some older information may remain rankable with a penalty before reaching that cutoff.

### Unconfirmed observations

Unknown patient observations are not silently converted into confirmed facts.

For example, an unconfirmed breathing observation remains `Unknown` in storage, while the trigger logic handles it conservatively and generates a review flag.

These are prototype rules and require clinical validation before real-world use.

---

## 📊 Benchmark & Evaluation

RoadAid includes a synthetic benchmark to compare its routing behavior against two baseline strategies.

### Benchmark configuration

| Parameter | Value |
|---|---:|
| Synthetic crash scenarios | 200 |
| Synthetic facilities | 5 |
| Patient count per scenario | 1 |
| Travel-time fallback | Haversine-based |
| Simulated hidden facility failures | After 3 hours |

The benchmark uses synthetic ground-truth assumptions and is designed to evaluate routing behavior under controlled conditions.

It is not a real-world clinical trial or a validated simulation of actual NH-765 traffic and hospital operations.

### Benchmark results

| Metric | Nearest Hospital | Nearest-Capable | RoadAid |
|---|---:|---:|---:|
| Successful scenarios | 37 / 200 | 123 / 200 | 123 / 200 |
| Success rate | 18.5% | 61.5% | 61.5% |
| Median estimated definitive time | 31.51 min | 66.44 min | 73.65 min |

### RoadAid decision distribution

| Decision | Scenarios |
|---|---:|
| Direct Definitive | 79 |
| Direct Bypass Fallback | 48 |
| Stabilize First | 31 |
| Unresolved | 42 |
| **Total** | **200** |

### Interpreting the results

The nearest-hospital baseline achieves an 18.5% success rate under the benchmark assumptions.

Both nearest-capable and RoadAid achieve 61.5%.

RoadAid does not outperform the nearest-capable baseline in success rate in this benchmark. Its median estimated definitive-care time is also approximately 7.2 minutes higher.

These results should not be presented as proof that RoadAid is faster or clinically more effective.

The benchmark helps examine the routing pipeline, its decision categories, and its trade-offs under the selected synthetic assumptions.

### Benchmark limitations

- Crash coordinates are uniformly generated inside a bounding box, not sampled from actual NH-765 road segments.
- Travel time uses a Haversine-based fallback rather than validated live traffic routing.
- Synthetic ground-truth facility ages are independent of hospital tier.
- Facility failures and readiness conditions are simulated.
- The benchmark does not establish clinical effectiveness or real-world performance.

---

## 📁 Project Structure

```text
RoadAid/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── hospitals.py
│   │   │   ├── incidents.py
│   │   │   └── routing.py
│   │   │
│   │   ├── benchmark/
│   │   │   ├── baselines.py
│   │   │   ├── ground_truth.py
│   │   │   ├── metrics.py
│   │   │   ├── runner.py
│   │   │   └── scenarios.py
│   │   │
│   │   ├── engine/
│   │   │   ├── config.py
│   │   │   ├── config_check.py
│   │   │   ├── filters.py
│   │   │   ├── ranking.py
│   │   │   ├── service.py
│   │   │   └── trigger.py
│   │   │
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── websocket/
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── seed.py
│   │   └── seed_demo.py
│   │
│   ├── data/
│   │   ├── demo_hospitals.json
│   │   ├── hospital_candidates.json
│   │   ├── hospitals.json
│   │   └── README.md
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── ...
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── utils/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── README.md
│
├── screenshots/
│   ├── reporter-portal.png
│   ├── dispatcher-portal.png
│   └── hospital-portal.png
│
├── .gitignore
└── repository-tree.txt
```

The tree is abbreviated for readability. The backend also contains additional models, schemas, services, migrations, validation utilities, and tests.

---

## 🚀 Getting Started

Follow these steps to run RoadAid locally.

### Prerequisites

Make sure you have:

- Python 3.11
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Vishwak-Tech/RoadAid.git
cd RoadAid
```

### 2. Start the backend

Open a terminal:

```bash
cd backend
```

Create a virtual environment:

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
python -m uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

### 3. Start the frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

### 4. Open RoadAid

Visit:

```text
http://localhost:5173
```

Explore the Reporter, Dispatcher, and Hospital portals.

### Demo data

Hospital and demonstration data files are available under:

```text
backend/data/
```

Database initialization and demo seeding utilities are available in the backend.

Use the repository's documented initialization and seed sequence when preparing a fresh database. Avoid resetting an existing database without checking the effect of the seed scripts.

To refresh simulated operational timestamps for the normal demo hospitals, run the following command from the backend directory:

```bash
python -m app.refresh_demo_hospitals
```

This utility refreshes demonstration timestamps while preserving the intentionally stale capability timestamp used in the demo. It does not change capability, bed, or diversion values.

---

## 🔌 API Overview

RoadAid exposes REST endpoints through FastAPI.

### Health

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check backend health |

### Incidents

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/incidents` | Submit an incident |
| GET | `/api/v1/incidents` | Retrieve incidents |

### Hospitals

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/hospitals` | Retrieve hospital information |

### Hospital Cases

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/hospitals/{hospital_id}/cases` | Retrieve cases assigned to a hospital |
| POST | `/api/v1/hospitals/{hospital_id}/cases/{case_id}/decision` | Submit an accept or divert decision |

Hospital case decisions use:

```text
ACCEPTED
DIVERTED
```

The backend validates hospital ownership and permits a decision only while the case is pending.

Case updates and audit events are handled transactionally. Real-time notifications are broadcast after the database commit.

### WebSocket

```text
/ws/dispatcher
```

Used for real-time dispatcher updates.

For the complete endpoint list, request schemas, and response examples, visit:

```text
http://127.0.0.1:8000/docs
```

---

## 🧪 Testing & Validation

RoadAid includes automated backend tests covering:

- API behavior.
- Incident and hospital schemas.
- Hospital filtering.
- Routing and ranking.
- Trigger logic.
- ETA calculations.
- Benchmark metrics.
- Hospital case management.
- Evaluation fingerprints.
- WebSocket behavior.

### Run backend tests

From the backend directory:

```bash
python -m pytest -q
```

### Run frontend lint

From the frontend directory:

```bash
npm run lint
```

### Build frontend for production

```bash
npm run build
```

### Current validation status

| Validation | Result |
|---|---|
| Backend automated tests | 111 passed, 1 warning |
| Frontend ESLint | Passed |
| Frontend production build | Passed |
| Reporter workflow | Manually verified |
| Dispatcher workflow | Manually verified |
| Hospital accept/divert workflow | Manually verified |
| WebSocket coordination | Manually verified |

**Note:** The frontend production build currently reports a non-fatal JavaScript chunk-size warning above 500 kB. The build completes successfully.

---

## 🔐 Data Integrity & Safety

RoadAid is designed to distinguish observations, assumptions, and verified information.

### 1. Human approval

A routing recommendation does not automatically create a dispatch. Explicit dispatcher approval is required.

### 2. Unknown patient observations

Patient observations support `True`, `False`, and `Unknown`.

Unknown values are preserved rather than silently converted into confirmed facts.

### 3. Duplicate incident handling

Potentially duplicate reports are grouped using a prototype matching window of:

- 250 metres.
- 10 minutes.

Conflicting observations are preserved for review rather than silently combined.

### 4. Hospital information freshness

The routing engine evaluates information freshness and applies configured staleness rules.

### 5. Hospital case integrity

Hospital decisions validate ownership and pending status. Audit events are recorded as part of the transaction, and real-time notifications are broadcast after the database commit.

### 6. Real and synthetic data separation

RoadAid distinguishes public-source hospital identity research from synthetic readiness telemetry, simulated capacity values, and synthetic benchmark scenarios.

Synthetic operational values must never be interpreted as live hospital status.

### 7. Clinical limitations

RoadAid records incident observations and evaluates routing rules. It does not diagnose patients or prescribe treatment.

Routing assumptions and capability requirements require clinical and operational validation before real-world deployment.

---

## ⚠️ Limitations

RoadAid is an early-stage prototype with the following limitations:

1. **Geographical scope:** The initial study focuses on NH-765 rather than multiple highways.
2. **Hospital capability verification:** Public identity and address records do not establish all trauma-care capabilities.
3. **Simulated readiness:** Hospital availability, beds, and operational telemetry are demonstration data, not live hospital integrations.
4. **Travel-time estimation:** The current benchmark uses a Haversine-based fallback rather than validated real-time traffic data.
5. **Synthetic evaluation:** The benchmark uses synthetic scenarios and does not prove clinical effectiveness.
6. **Clinical validation:** The routing logic has not been validated for actual emergency medical use.
7. **Production readiness:** The prototype is not certified or deployed as an operational emergency response service.

These limitations are important when interpreting the project's results and intended use.

---

## 🔭 Future Improvements

Potential future development includes:

- Integrating validated road-network and real-time traffic data.
- Establishing a verified hospital capability-data collection process.
- Integrating trusted live hospital availability information.
- Expanding the geographical study to additional highway corridors.
- Improving multilingual speech recognition in noisy environments.
- Strengthening routing evaluation using realistic road-network scenarios.
- Conducting clinical and emergency-operations expert reviews.
- Improving deployment, security, monitoring, and production reliability.

---

## 🤝 Contributing

Contributions, feedback, and suggestions are welcome.

To contribute:

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Run the available tests and lint checks.
5. Submit a pull request describing your changes.

Please avoid introducing unverified medical capability claims or presenting synthetic demonstration data as real-world operational information.

---

## 🎯 Our Vision

RoadAid explores a different approach to highway crash response: moving beyond the assumption that the nearest hospital is always the right destination.

By combining capability-aware routing, explainable recommendations, human approval, and hospital coordination, the project aims to demonstrate how emergency-response decisions can become more structured and transparent.

Starting with NH-765, RoadAid aims to establish a foundation that can eventually be evaluated and extended to other highway corridors.

**RoadAid — Right Hospital. Right Response. Better Coordination.**

---

**Built as a research and hackathon prototype.**
