# NetGuardian — AI-Powered Digital Twin for Network Security

> **"See your network. Understand the risk. Simulate the threat. Protect the system."**

---

## 1. Introduction

**NetGuardian** is an educational and operational **Cybersecurity Digital Twin & Telemetry Analytics Platform**. It pairs passive metadata monitoring with a synchronized in-memory graph model (`NetworkX`), deterministic security detection heuristics, and role-based unsupervised Machine Learning (`Isolation Forest`) so security analysts and students can visualize blast radius, inspect explainable anomalies, test safe *What-If* lateral movement scenarios, and simulate non-destructive containment before touching production hardware.

---

## 2. Problem Statement

Traditional entry-level network monitors often suffer from three gaps:
1. **Flat Log Fatigue:** High-volume alert tables obscure which hosts can physically reach critical infrastructure (e.g., application servers or crown-jewel databases).
2. **Opaque Black-Box Scores:** Statistical anomaly engines emit raw outlier numbers without explaining *which* traffic feature deviated from expected device behavior.
3. **Unsafe Remediation Guesswork:** Operators lack a dry-run sandbox to test whether quarantining a suspicious laptop actually severs attacker reachability toward protected assets.

---

## 3. Objectives

- Maintain a continuously synchronized **Network Digital Twin** differentiating structural infrastructure links from observed traffic edges.
- Deliver **dual-layer detection**: deterministic Layer-1 rules (`UNKNOWN_DEVICE`, `PORT_SCAN`, `TRAFFIC_ANOMALY`, `SUSPICIOUS_OUTBOUND`, `CRITICAL_ASSET_ACCESS`, `FAILED_AUTH`) paired with Layer-2 **Role-Based Isolation Forest** anomaly scoring across 8 standardized flow features.
- Provide **non-circular, zero-double-counting Device Risk, Trust, and Health scoring** with item-by-item plain-language factor breakdowns.
- Enable **safe What-If Attack-Path Simulation** and **Simulated Isolation** strictly in memory (zero live exploit payloads or hardware modifications).
- Separate **SIMULATED** and **OBSERVED** telemetry transparently across dashboards, SQL-aggregated analytics charts, and 11-section PDF/HTML security reports.

---

## 4. Features

- **Synchronized Digital Twin Topology**: Force-directed/hierarchical canvas distinguishing routers, switches, endpoints, servers, databases, and rogue hosts.
- **Dual-Layer Threat Detection & De-duplication**: 6 deterministic heuristics + 8-feature role-partitioned Isolation Forest deduplicating open alerts by `(event_type, source_device)`.
- **Explainable AI (`Why was this flagged?`)**: Concrete multipliers against learned role baselines (`ROLE_BASELINES`), explicitly marked as statistical advisory signals rather than proof of attack.
- **Safe What-If Attack Simulation**: Computes shortest lateral paths over structural links, weighted Path Risk (`0–100`), and control recommendations.
- **12-Step Guided Security Demo**: 1-click end-to-end campus incident walkthrough (`Start Demo`) with Auto-Play, step-by-step pacing, and 1-click baseline reset.
- **Server-Aggregated Analytics & PDF Reports**: 7 light-themed accessible charts (`15m`, `1h`, `All Data`; `SIMULATED` vs `OBSERVED` filter; `Show as table` toggles) and an 11-section executive PDF/HTML Security Report.
- **In-App Help & Glossaries**: Dedicated `Help` page plus inline *"What does this mean?"* tooltips for `Risk Score`, `Trust Score`, `AI Anomaly Score`, `Digital Twin`, and `What-If Simulation`.
- **RBAC, CSRF & Audit Integrity**: Salted PBKDF2-HMAC-SHA256 (`600,000` iterations), JWT (`HttpOnly` + `SameSite=Strict` cookies + Bearer header), double-submit `X-CSRF-Token`, strict CSP headers, and append-only `audit_logs` protected by SQLite triggers.

---

## 5. Architecture

```text
                  ┌──────────────────────────────┐
                  │   ADMINISTRATOR / ANALYST    │
                  └──────────────┬───────────────┘
                                 │ Browser (HTTPS / Cookie + CSRF)
                                 ▼
                  ┌──────────────────────────────┐
                  │   REACT + VITE CONSOLE (UI)  │
                  │ Light Theme · 768px Tablet+  │
                  └──────────────┬───────────────┘
                                 │ REST / JSON (OpenAPI 3.1)
                                 ▼
                  ┌──────────────────────────────┐
                  │     FASTAPI BACKEND CORE     │
                  ├──────────────┬───────────────┤
                  │ Auth & RBAC  │ SQL Analytics │
                  │ Health Score │ PDF Reports   │
                  └──────┬───────┴───────┬───────┘
                         │               │
        ┌────────────────┴───────────────┴────────────────┐
        ▼                                                 ▼
┌──────────────────┐                            ┌───────────────────┐
│ RULE ENGINE (L1) │                            │ AI / ML ENGINE(L2)│
│ 6 Heuristics     │                            │ Isolation Forest  │
└────────┬─────────┘                            └─────────┬─────────┘
         │                                                │
         └───────────────────────┬────────────────────────┘
                                 ▼
                    ┌─────────────────────────┐
                    │   DIGITAL TWIN ENGINE   │
                    │ NetworkX Structural Graph│
                    └────────────┬────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │    SQLITE RELATIONAL    │
                    │  DB + Append-Only Audit │
                    └─────────────────────────┘
```

---

## 6. Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18, Vite, Lucide React, Light-Theme Accessible CSS (`>= 768px` tablet responsive) |
| **Backend** | Python 3.10+, FastAPI, Uvicorn, SQLAlchemy, Pydantic v2, NetworkX |
| **Machine Learning** | Scikit-learn (`IsolationForest`), NumPy |
| **PDF & Reporting** | ReportLab / pure-Python PDF export + print-friendly HTML view |
| **Security & Auth** | Salted PBKDF2-HMAC-SHA256 (600,000 iterations), PyJWT, Double-Submit CSRF, Strict CSP |
| **Database** | SQLite (with WAL-safe indexing & append-only triggers on `audit_logs`) |
| **Testing & Audit** | Pytest, Coverage (`pytest-cov`), Playwright Chromium, Axe-Core accessibility checks |

---

## 7. Installation (Windows & Linux)

### Prerequisites
- **Python**: `3.10` to `3.14` (`python` / `python3`)
- **Node.js**: `v18+` with `npm`
- **Git**: for cloning the repository

### Step 1: Clone the Repository
```bash
git clone https://github.com/Anirudha006/NetGuardian.git
cd NetGuardian
```

### Option A: Windows (PowerShell — Run from Repository Root)
1. **Create & activate Python virtual environment**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. **Install backend dependencies**:
   ```powershell
   pip install -r backend\requirements.txt
   ```
3. **Install frontend dependencies**:
   ```powershell
   npm --prefix frontend install
   ```

### Option B: Linux / macOS (Bash — Run from Repository Root)
1. **Create & activate Python virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
2. **Install backend dependencies**:
   ```bash
   pip install -r backend/requirements.txt
   ```
3. **Install frontend dependencies**:
   ```bash
   npm --prefix frontend install
   ```

---

## 8. Configuration

Configuration is managed via `backend/app/config.py` (`pydantic-settings`) and optional `.env` overrides in the backend working directory (never commit `.env` files to Git).

| Variable | Default (Dev) | Purpose |
|---|---|---|
| `ENVIRONMENT` | `development` | Set to `production` to enforce high-entropy secrets and non-default passwords at startup |
| `DATABASE_URL` | `sqlite:///./netguardian.db` | SQLAlchemy database connection URI |
| `SECRET_KEY` | *(dev default)* | JWT HS256 signing key (must be >= 32 chars in `production`) |
| `CORS_ORIGINS` | `http://localhost:5173,...,5175` | Comma-separated allowed browser origins |
| `SYSTEM_MODE` | `SIMULATION` | Operating mode (`SIMULATION` or `LIVE`) |
| `PORT_SCAN_THRESHOLD` | `15` | Unique destination ports within 60s triggering `PORT_SCAN` |
| `TRAFFIC_ANOMALY_THRESHOLD` | `3.0` | Baseline multiplier triggering `TRAFFIC_ANOMALY` |
| `FAILED_AUTH_THRESHOLD` | `5` | Failed auth attempts within 30s triggering `FAILED_AUTH` |
| `MAX_TRAFFIC_RECORDS` | `50000` | Rolling retention limit for stored flow rows |

---

## 9. Database Setup

Initialize the SQLite schema, append-only audit triggers, default settings, demo users, and 12 baseline network devices:

- **Windows (PowerShell)**:
  ```powershell
  $env:PYTHONPATH = "backend"
  python -c "from app.database import Base, engine, SessionLocal; from app.utils.seed_data import seed_database; Base.metadata.create_all(bind=engine); db = SessionLocal(); seed_database(db); db.close()"
  ```
- **Linux / macOS (Bash)**:
  ```bash
  PYTHONPATH=backend python3 -c "from app.database import Base, engine, SessionLocal; from app.utils.seed_data import seed_database; Base.metadata.create_all(bind=engine); db = SessionLocal(); seed_database(db); db.close()"
  ```

Running `uvicorn` also invokes idempotent schema migrations and database seeding automatically on startup.

---

## 10. Running Backend

Start the FastAPI API server from the repository root:

```bash
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```
- Base API: `http://127.0.0.1:8000/`
- Interactive Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc UI: `http://127.0.0.1:8000/redoc`

### Demo Credentials (**DEMO ONLY — DO NOT USE IN PRODUCTION**)

> [!CAUTION]
> **DEMO ONLY:** These credentials exist strictly for local educational demonstrations. Production deployments refuse startup (`ENVIRONMENT=production`) if default keys or demo passwords remain active.

| Role | Username | Password (**DEMO ONLY**) | Privileges |
|---|---|---|---|
| **Admin** | `admin` | `admin123` | Full control: user provisioning, device CRUD, system settings, collector toggle, full reset |
| **Analyst** | `analyst` | `analyst123` | Operational triage: view topology, run What-If/simulation, isolate/restore hosts, analytics & PDF reports |

---

## 11. Running Frontend

In a second terminal from the repository root:

```bash
npm --prefix frontend run dev
```
- Console URL: `http://localhost:5175/` (or the Vite URL printed in your terminal)
- Production bundle build: `npm --prefix frontend run build`

---

## 12. Simulation Mode

By default (`SYSTEM_MODE=SIMULATION`), NetGuardian synthesizes safe background network flows (`data_source="SIMULATED"`) every simulation tick across the 12 baseline devices:
- **Pause / Resume / Step Controls**: Available in the Console for deterministic inspection.
- **Safe Event Injection**: Inject simulated `PORT_SCAN`, `TRAFFIC_ANOMALY`, `UNKNOWN_DEVICE`, `FAILED_AUTH`, `SUSPICIOUS_OUTBOUND`, or `CRITICAL_ASSET_ACCESS` scenarios without sending real attack traffic.
- **12-Step Guided Demo (`Start Demo`)**: Walks step-by-step from a 100% healthy campus network through rogue join, port scan, rule + AI alerting, What-If path traversal (`Rogue-Laptop-99 -> Switch -> Server -> Database`, Path Risk `80.25`), and Simulated Isolation (reachable paths reduced to `0`, rogue host risk reduced to `10.0`, network health `90.0%`).

---

## 13. Live Monitoring Mode

NetGuardian optionally supports passive, **metadata-only** packet collection (`data_source="OBSERVED"`) on authorized local interfaces.

> [!WARNING]
> **Authorization & Verification Notice:**
> - **Authorized Networks Only:** Enable Live Mode **strictly on networks you own or have explicit written authorization to monitor**.
> - **Not Verified Against Real LAN Hardware in Automated CI:** Automated test suites verify live collection logic using synthetic packet frames and mocks; passive Npcap/Linux sniff validation on physical LANs requires manual verification via `scripts/live_selftest.py`.
> - **Zero-Payload Guarantee:** NetGuardian inspects only Layer 3/4 metadata headers (source/destination IP, port, protocol, packet count, byte length) and never stores packet payloads or credentials.

### Windows Setup (Npcap & Scapy)
1. Install **Npcap** from [https://npcap.com](https://npcap.com) with **"Install Npcap in WinPcap API-compatible Mode"** checked.
2. Install Scapy: `pip install scapy`
3. From an elevated PowerShell prompt at repository root, verify interface metadata capture (10s dry-run):
   ```powershell
   python scripts/live_selftest.py
   ```

### Linux Permissions & Capabilities
Grant raw capture capability without running permanently as full root:
```bash
sudo setcap cap_net_raw,cap_net_admin=eip $(readlink -f $(which python3))
python3 scripts/live_selftest.py
```

Detailed hardware lab rollout architecture is documented in [`docs/DEPLOYMENT_PLAN.md`](docs/DEPLOYMENT_PLAN.md).

---

## 14. AI Model

Layer 2 behavioral analysis (`backend/app/ml/model.py`, `feature_extractor.py`, `explainer.py`) trains role-specific **Isolation Forest** models (`contamination=0.02`, `random_state=42`) across **8 standardized flow features**:
`packet_count`, `bytes`, `connection_count`, `connection_duration`, `unique_destination_ports`, `unique_destination_ips`, `failed_connections`, `traffic_rate`.

- Flows with `anomaly_score >= 0.58` are flagged `ANOMALOUS`, mapped to `High` (`>= 0.75`), `Medium` (`0.55–0.749`), or `Low` (`< 0.55`) confidence tiers.
- **Model Performance**: On the synthetic validation benchmark (2,250 samples: 2,000 normal, 250 anomalous), the Isolation Forest achieves **94.9% precision**, **67.6% recall**, and **79.0% F1-score** (TP: 169, FP: 9, TN: 1,991, FN: 81). The 67.6% recall prioritizes high precision and near-zero false alarms (0.45% FPR) to prevent analyst alert fatigue, pairing with Layer 1 deterministic rules for defense-in-depth.
- **Advisory Disclaimer**: An AI anomaly reflects a statistical deviation from the learned role baseline, **not definitive proof of a cyberattack**. Full formulas and role baselines live in [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).

---

## 15. Digital Twin

The **Digital Twin Engine** (`backend/app/digital_twin/twin_engine.py`) mirrors database devices and structural topology into a live **NetworkX graph**:
- Explicitly distinguishes `structural` infrastructure edges (Router/Switch/Server/Database wiring) from dynamic `observed` flow edges.
- Tracks live DB-vs-graph synchronization state (`SYNCHRONIZED` / `OUT OF SYNC`).
- Supports non-destructive **Simulated Isolation** (`is_isolated = True`), severing graph edges and applying `-10.0` pts device risk containment credit (`calculate_device_risk_breakdown`).

---

## 16. What-If Simulation

The **What-If Simulation Engine** (`POST /api/simulation/what-if`) answers *"What systems could be impacted if this host were compromised?"* safely in memory:
- Traverses structural links only, automatically excluding `Internet`, `OFFLINE`, and `ISOLATED` nodes.
- Calculates weighted **Simulated Path Risk** (`0–100`) labeled `HYPOTHETICAL`:
  $$\text{Path Risk} = 0.30 \times R_{\text{source}} + 0.35 \times C_{\text{target}} + 0.15 \times H_{\text{proximity}} + 0.20 \times T_{\text{avg}}$$
- Prioritizes paths reaching `CRITICAL` crown-jewel assets (`Database`) and recommends concrete defensive controls.

---

## 17. API Documentation

- Complete endpoint matrix with OpenAPI 3.1 schemas, error codes (`400`, `401`, `403`, `404`, `422`), required RBAC roles, and CSRF rules: [`docs/API.md`](docs/API.md)
- Regenerate anytime from live FastAPI schema: `python scripts/generate_api_docs.py`
- Interactive docs when running backend: `http://127.0.0.1:8000/docs`

---

## 18. Testing

Every test runs against isolated temporary SQLite databases (`backend/tests/conftest.py`), leaving development databases completely untouched:

```powershell
cd backend
python -m pytest -v
```
- **Code Coverage** (run from `backend/`):
  ```powershell
  python -m pytest --cov=app --cov-report=term-missing
  ```
- Latest test outputs, per-file coverage breakdown, latency benchmarks, and Playwright UI/XSS/axe-core audits are recorded in [`TEST_RESULTS.md`](TEST_RESULTS.md).

---

## 19. Limitations

1. **Simulation Baseline Bias**: AI training data and default baseline flows derive from a synthetic campus corpus (`v1`), which must be re-baselined when deployed onto production enterprise traffic.
2. **Metadata-Only Inspection (No DPI)**: Live capture intentionally excludes Layer-7 application payloads, so encrypted C2 tunneling using normal byte rates and standard HTTPS ports (`443`) cannot be detected by payload signatures.
3. **Rule Threshold Sensitivity**: Static rule defaults (`PORT_SCAN_THRESHOLD=15`, `TRAFFIC_ANOMALY_THRESHOLD=3.0x`) may miss slow low-and-slow reconnaissance spread across extended hours or trigger false positives during legitimate software updates.
4. **Live Hardware Not Tested in CI**: Automated tests use mocked/synthetic packet frames (`live_collector.py` mock capture); real Npcap/SPAN hardware capture depends on manual host testing with `scripts/live_selftest.py`.
5. **Advisory AI Layer & 67.6% Recall Tradeoff**: Statistical anomaly detection highlights divergence from learned density clusters; human analyst review is required before treating any alert as a confirmed breach. The model yields 94.9% precision with 67.6% recall (81 false negatives on subtle/low-entropy flows), making Layer 1 deterministic rules essential for comprehensive threat coverage.
6. **Non-Destructive Isolation**: Simulated isolation modifies only the Digital Twin graph and database flags; it does **not** issue SSH/NETCONF/SNMP ACL commands to real managed switches.
7. **Single-Node SQLite Scaling**: Default SQLite persistence targets educational labs (`<= 50,000` retained traffic rows); high-throughput enterprise deployments require migrating to PostgreSQL/TimescaleDB.
8. **ARP/L2 Spoofing Outside Scope**: Without switch DHCP-snooping/802.1X telemetry, MAC/IP spoofing inside the same broadcast domain is inferred only as inventory mismatch or anomalous flow divergence.

---

## 20. Future Scope

- **Phase 2 (Real-Time Lab Rollout & SPAN Integration)**: Deploy dedicated capture sensor (Raspberry Pi / Linux collector with dual NIC) attached to a managed switch SPAN/mirror port, paired with custom baselines calibrated per campus subnet.
- **Phase 3 (Deep Learning & Time-Series Sequencing)**: Augment Isolation Forest with LSTM/Autoencoder sequence models to detect slow multi-hour exfiltration, paired with PostgreSQL + Redis streaming ingestion.
- **Phase 4 (Controlled SOAR Playbooks & Federation)**: Optional read/write adapter connectors (with explicit human-approval gates) to push validated quarantine VLAN/ACL rules to Cisco/Aruba/MikroTik switches, multi-subnet federated Digital Twins, and SIEM syslog/STIX export.

---

## 21. Security Notes

- **Password Storage**: Salted `PBKDF2-HMAC-SHA256` at `600,000` iterations enforcing minimum password complexity on creation/rotation.
- **Session & CSRF Protection**: Dual Bearer JWT and `HttpOnly`, `SameSite=Strict` cookie sessions protected by double-submit `X-CSRF-Token` validation on state-changing routes.
- **Browser Hardening & XSS Defense**: Stored and DOM XSS protection is provided by React's context-aware JSX string-escaping engine (which renders user inputs strictly as inert text nodes via `document.createTextNode`). FastAPI middleware enforces strict CSP (`default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'`) and `X-Frame-Options: DENY` on backend API responses. In production, an enterprise reverse proxy (e.g. Nginx or Caddy) is required to serve the frontend SPA `index.html` with CSP headers (and in development, Vite dev server sends matching headers).
- **Audit Log Protection**: SQLite `BEFORE UPDATE` and `BEFORE DELETE` triggers enforce append-only immutability on `audit_logs`.
- **No Sensitive Files Tracked**: `.env`, `*.db`, and runtime secrets are excluded via `.gitignore`.

---

## 22. Troubleshooting

| Symptom | Likely Cause | Resolution |
|---|---|---|
| `CORS` / login cookie error in browser | Accessing frontend on mismatched hostname (`127.0.0.1` vs `localhost`) | Open `http://localhost:5175` cleanly or add origin to `CORS_ORIGINS` |
| `uvicorn` says module `app` not found | Executed uvicorn without `--app-dir backend` | Run `python -m uvicorn app.main:app --app-dir backend` from repository root |
| Empty charts on `Analytics` | No flows generated in selected `15m` / `1h` window or `OBSERVED` filter active | Switch filter to `All Data` & `Simulated`, or trigger a Simulation Pulse / Demo |
| Live capture fails on Windows | Npcap missing or not running with admin rights | Install Npcap with WinPcap compatibility + `pip install scapy` and run elevated |
| `pydantic` / NumPy import error in custom script | Virtual environment not activated | Activate `.\venv\Scripts\Activate.ps1` (Windows) or `source venv/bin/activate` (Linux) |

---

## Documentation Index

- [`docs/API.md`](docs/API.md) — Complete REST & OpenAPI Reference (57 endpoints, RBAC, CSRF)
- [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) — Verified Risk, Trust, Health, Path Risk & AI Formulas
- [`docs/DEPLOYMENT_PLAN.md`](docs/DEPLOYMENT_PLAN.md) — Real Campus/Lab Network SPAN Deployment Architecture
- [`docs/USE_CASES.md`](docs/USE_CASES.md) — Admin (8) & Analyst (5) Role Use Cases
- [`docs/diagrams/README.md`](docs/diagrams/README.md) — 11 Architecture, Flow, Twin, ER & Sequence Diagrams
- [`docs/report/README.md`](docs/report/README.md) — 14-Chapter Academic Project Report
- [`docs/VIVA_QUESTIONS.md`](docs/VIVA_QUESTIONS.md) — 42 Viva Voce Defense Q&As
- [`docs/5_MINUTE_PITCH_GUIDE.md`](docs/5_MINUTE_PITCH_GUIDE.md) — 5-Minute Live Demonstration Script
- [`docs/FINAL_CHECKLIST.md`](docs/FINAL_CHECKLIST.md) — Verification Checklist Across 17 Success-Flow Steps
- [`TEST_RESULTS.md`](TEST_RESULTS.md), [`DECISIONS.md`](DECISIONS.md), [`PROJECT_STATUS.md`](PROJECT_STATUS.md)

---

## Educational Safety Notice

NetGuardian is designed strictly for **defensive cybersecurity education, authorized network monitoring research, and academic demonstrations**. It contains zero exploit payloads, malware, or destructive automation; What-If traversal and containment run safely inside the Digital Twin graph.
