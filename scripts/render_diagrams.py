"""
Generates and renders all 11 NetGuardian Mermaid diagrams (.mmd -> .svg & .png)
into docs/diagrams/ using headless Chromium + Mermaid v11.
"""
import os
import httpx
from playwright.sync_api import sync_playwright

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIAG_DIR = os.path.join(ROOT_DIR, "docs", "diagrams")
CACHE_JS = os.path.join(
    ROOT_DIR,
    "docs",
    "diagrams",
    "mermaid.min.js",
)
os.makedirs(DIAG_DIR, exist_ok=True)
os.makedirs(os.path.dirname(CACHE_JS), exist_ok=True)

DIAGRAMS = {
    "01_system_architecture": """flowchart TD
    UI["React 18 + Vite Security Console (Light Theme >=768px)"]
    API["FastAPI Backend (OpenAPI 3.1, JWT + Cookie + CSRF)"]
    RBAC["RBAC Security Layer (ADMIN / ANALYST / PBKDF2-SHA256)"]
    COL["Telemetry Collector (Simulation Mode / Authorized Live Scapy)"]
    L1["Layer 1: Deterministic Rule Engine (6 Heuristics)"]
    L2["Layer 2: Role-Based Isolation Forest (8 Features + Explainer)"]
    TWIN["Digital Twin Engine (NetworkX In-Memory Graph)"]
    SIM["What-If Simulation & Simulated Isolation"]
    SQL["SQLite Database + Append-Only Audit Triggers"]
    REP["SQL Analytics Aggregator & 11-Section PDF Reporter"]

    UI -->|"HTTPS REST + X-CSRF-Token"| API
    API --> RBAC
    RBAC --> COL
    RBAC --> L1
    RBAC --> TWIN
    RBAC --> REP
    COL -->|"L3/L4 Metadata Only"| SQL
    COL --> L1
    L1 -->|"Flow Feature Vector"| L2
    L1 -->|"Deduplicated Alerts"| SQL
    L2 -->|"Anomaly Score & Reasons"| SQL
    SQL <-->|"Bidirectional Sync"| TWIN
    TWIN --> SIM
    SIM -->|"HYPOTHETICAL Path Risk"| UI
    REP -->|"PDF / Print View"| UI""",

    "02_data_flow": """flowchart LR
    SRC["Network Source (Simulated Generator OR Live Mirror Port)"]
    COL["Collector (Metadata Extraction - Zero Payload)"]
    TAG["Provenance Tagger (SIMULATED vs OBSERVED)"]
    DB_TR[("traffic_records Table")]
    FEAT["Feature Extractor (8 Standardized Metrics)"]
    RULES["Rule Engine (PORT_SCAN, UNKNOWN, SPIKE, AUTH, OUTBOUND, CRIT_DB)"]
    ML["Isolation Forest + Role Baseline Explainer"]
    ALERT[("alerts & security_events Tables")]
    CALC["Explainable Health & Risk Calculator"]
    TWIN["Digital Twin Graph Sync"]
    VIZ["Dashboard, Analytics Charts & PDF Report"]

    SRC --> COL --> TAG --> DB_TR
    DB_TR --> FEAT
    FEAT --> RULES
    FEAT --> ML
    RULES --> ALERT
    ML --> ALERT
    ALERT --> CALC --> TWIN --> VIZ
    DB_TR -->|"Server SQL GROUP BY"| VIZ""",

    "03_network_topology": """flowchart TD
    WAN["Internet Gateway (WAN - Excluded from Internal What-If)"]
    RTR["Router (192.168.1.1 - Gateway)"]
    SW["Core Switch (192.168.1.2 - Managed L2/L3)"]
    PC1["Lab-PC-01 (192.168.1.10)"]
    PC2["Lab-PC-02 (192.168.1.11)"]
    LAP["Faculty-Laptop (192.168.1.12)"]
    CAM["IoT-Camera (192.168.1.15)"]
    PRT["Office-Printer (192.168.1.16)"]
    SRV["App-Server (192.168.1.20 - HIGH Criticality)"]
    DB["Crown-Jewel Database (192.168.1.21 - CRITICAL)"]
    ROGUE["Rogue-Laptop-99 (192.168.1.199 - Unregistered)"]

    WAN <-->|"Structural"| RTR
    RTR <-->|"Structural"| SW
    SW <-->|"Structural"| PC1
    SW <-->|"Structural"| PC2
    SW <-->|"Structural"| LAP
    SW <-->|"Structural"| CAM
    SW <-->|"Structural"| PRT
    SW <-->|"Structural"| SRV
    SRV <-->|"Segmented DB Access"| DB
    SW -.->|"Rogue Observed Join"| ROGUE""",

    "04_digital_twin_architecture": """flowchart TD
    DB[("SQLite State (devices, network_connections, alerts)")]
    SYNC["sync_from_database()"]
    G["NetworkX Graph (Nodes + Attributes: risk, trust, status, isolated)"]
    EST["Structural Edges (Router-Switch-Servers-Endpoints)"]
    EOB["Observed Edges (Active Runtime L3/L4 Flows)"]
    CHK["check_sync_status() -> SYNCHRONIZED / OUT OF SYNC"]
    BRK["calculate_device_risk_breakdown()"]
    ACT["Simulated Isolation (Cut Graph Links + -10.0 Containment Credit)"]

    DB --> SYNC --> G
    G --> EST
    G --> EOB
    G --> CHK
    CHK --> DB
    DB --> BRK --> G
    ACT --> G""",

    "05_ai_pipeline": """flowchart LR
    RAW["Raw Traffic Window (30s)"]
    EXT["8-Feature Extractor (packets, bytes, conns, dur, u_ports, u_ips, fails, rate)"]
    ROUTE{"Role Router"}
    M1["Endpoint Isolation Forest"]
    M2["Server Isolation Forest"]
    M3["IoT / Network / Global Forest"]
    CAL["Score Calibrator (Outlier 0.60..0.95 / Inlier 0.08..0.45)"]
    EXP["XAI Baseline Comparator (ROLE_BASELINES)"]
    OUT["Advisory Output (Score >= 0.58 ANOMALOUS + Plain Reasons + Disclaimer)"]

    RAW --> EXT --> ROUTE
    ROUTE --> M1 --> CAL
    ROUTE --> M2 --> CAL
    ROUTE --> M3 --> CAL
    CAL --> EXP --> OUT""",

    "06_threat_detection_pipeline": """flowchart TD
    FLOW["Ingested Traffic Flows (last 30s)"]
    R1["Check 1: UNKNOWN_DEVICE (conf 0.95)"]
    R2["Check 2: PORT_SCAN >= 15 ports (conf 0.92)"]
    R3["Check 3: FAILED_AUTH >= 5 fails (conf 0.91)"]
    R4["Check 4: SUSPICIOUS_OUTBOUND port 4444/6667/31337/23 (conf 0.90)"]
    R5["Check 5: CRITICAL_ASSET_ACCESS non-server to DB (conf 0.96)"]
    R6["Check 6: TRAFFIC_ANOMALY >= 3.0x baseline (conf 0.88)"]
    ML["Layer 2: Isolation Forest (score >= 0.58 across 2 windows)"]
    DEDUP{"Open Alert Exists for (event_type, source)?"}
    UPD["Increment occurrence_count + Update last_seen & AI Score"]
    NEW["Insert SecurityEvent + Alert (NEW)"]
    UPD_RISK["Recompute Device Risk, Trust & Network Health"]

    FLOW --> R1 & R2 & R3 & R4 & R5 & R6 --> ML --> DEDUP
    DEDUP -->|"Yes"| UPD --> UPD_RISK
    DEDUP -->|"No"| NEW --> UPD_RISK""",

    "07_what_if_simulation": """flowchart TD
    PICK["Analyst Selects Compromise Candidate Host"]
    FILT["Build Structural Subgraph (Exclude Internet, OFFLINE, ISOLATED)"]
    ISO{"Source Isolated or Offline?"}
    ZERO["Return 0 Reachable Systems (Risk 0.0 LOW)"]
    BFS["Shortest-Path Traversal to All Reachable Nodes"]
    FORM["Weighted Path Risk: 0.30*SrcRisk + 0.35*TgtCrit + 0.15*Hops + 0.20*AvgTrust"]
    PRIO["Prioritize Crown-Jewel Critical Paths (Database)"]
    REC["Render HYPOTHETICAL Path, Score Breakdown & Controls"]
    MIT["Optional Trigger: Simulated Isolation -> Re-run Yields 0 Paths"]

    PICK --> ISO
    ISO -->|"Yes"| ZERO
    ISO -->|"No"| FILT --> BFS --> FORM --> PRIO --> REC --> MIT""",

    "08_database_er": """erDiagram
    USERS ||--o{ AUDIT_LOGS : records
    USERS ||--o{ USER_NOTIFICATIONS_READ : marks
    DEVICES ||--o{ TRAFFIC_RECORDS : emits
    DEVICES ||--o{ NETWORK_CONNECTIONS : connects
    SECURITY_EVENTS ||--o{ ALERTS : generates
    ALERTS ||--o{ USER_NOTIFICATIONS_READ : tracks
    SIMULATION_RUNS ||--o{ ATTACK_PATHS : contains
    SYSTEM_SETTINGS {
        int id PK
        string key UK
        string value
    }
    USERS {
        int id PK
        string username UK
        string role
        string hashed_password
    }
    DEVICES {
        int id PK
        string device_name UK
        string ip_address UK
        string criticality
        float risk_score
        float trust_score
        boolean is_isolated
        boolean is_registered
    }
    ALERTS {
        int id PK
        int event_id FK
        string event_type
        string severity
        string status
        float ai_score
    }
    AUDIT_LOGS {
        int id PK
        string username
        string action
        datetime timestamp
    }""",

    "09_use_case": """flowchart LR
    ADMIN["Administrator (ADMIN)"]
    ANALYST["Security Analyst (ANALYST)"]

    subgraph NetGuardian Platform
        UC1(["Manage Users & Roles"])
        UC2(["Add / Delete Inventory Devices"])
        UC3(["Tune Thresholds & Toggle Live Mode"])
        UC4(["Inspect Append-Only Audit Logs"])
        UC5(["Reset Demo & Lab Baseline"])
        UC6(["Triage Alerts & Read AI Reasons"])
        UC7(["Inspect Digital Twin & Device Drawer"])
        UC8(["Run What-If & Simulated Isolation"])
        UC9(["View SQL Analytics & Export PDF Report"])
    end

    ADMIN --> UC1 & UC2 & UC3 & UC4 & UC5
    ADMIN -.-> UC6 & UC7 & UC8 & UC9
    ANALYST --> UC6 & UC7 & UC8 & UC9""",

    "10_sequence_detection": """sequenceDiagram
    participant NET as Campus Network / Sim
    participant COL as Collector (Metadata)
    participant FE as Feature Extractor (8D)
    participant DET as Rule & AI Engine
    participant DB as SQLite DB + Triggers
    participant TWIN as Digital Twin
    participant UI as Analyst Dashboard

    NET->>COL: Packet Headers / Synthetic Flow
    COL->>DB: Store L3/L4 Record (SIMULATED or OBSERVED)
    COL->>FE: Aggregate 30s Window Features
    FE->>DET: [packets, bytes, conns, dur, u_ports, u_ips, fails, rate]
    DET->>DET: Run 6 Rules + Role Isolation Forest
    DET->>DB: Deduplicate/Create SecurityEvent + Alert + Reasons
    DB->>TWIN: Sync Node Status & Recalculate Risk/Health
    UI->>DB: Poll /api/dashboard & /api/digital-twin/topology
    DB-->>UI: Degraded Health + Highlighted Rogue Node + AI Card""",

    "11_deployment": """flowchart LR
    INET["Internet / WAN"]
    RTR["Edge Router / Firewall (192.168.1.1)"]
    SW["Managed Switch (Port 24 = SPAN Mirror TX/RX)"]
    PC["Authorized Lab PCs / Faculty Laptops"]
    SRV["App Server (.1.20) & Crown-Jewel DB (.1.21)"]
    HOST["Monitoring Host / Raspberry Pi 4 or 5"]
    NIC_CAP["NIC 2: Promiscuous Tap (No IP - Metadata Only)"]
    NIC_MGT["NIC 1: Mgmt HTTPS Console (:8000 / :5175)"]

    INET <--> RTR
    RTR <--> SW
    SW <--> PC
    SW <--> SRV
    SW -.->|"Passive 1-Way SPAN Mirror"| NIC_CAP
    NIC_CAP --> HOST
    HOST --> NIC_MGT""",
}


def main():
    if not os.path.exists(CACHE_JS):
        print("Downloading mermaid.min.js to cache...")
        resp = httpx.get("https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js", timeout=20.0)
        resp.raise_for_status()
        with open(CACHE_JS, "w", encoding="utf-8") as f:
            f.write(resp.text)

    with open(CACHE_JS, "r", encoding="utf-8") as f:
        mermaid_js = f.read()

    # Write all .mmd files first
    for name, code in DIAGRAMS.items():
        mmd_path = os.path.join(DIAG_DIR, f"{name}.mmd")
        with open(mmd_path, "w", encoding="utf-8") as f:
            f.write(code.strip() + "\n")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1600, "height": 1200}, device_scale_factor=2)

        for name, code in DIAGRAMS.items():
            html = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8">
<style>
  body {{ margin: 0; padding: 24px; background: #ffffff; font-family: system-ui, sans-serif; }}
  #container {{ display: inline-block; background: #ffffff; }}
</style>
</head>
<body>
  <div id="container" class="mermaid">{code}</div>
  <script>{mermaid_js}</script>
  <script>
    mermaid.initialize({{ startOnLoad: true, theme: 'default', securityLevel: 'loose' }});
  </script>
</body>
</html>"""
            page.set_content(html, wait_until="load")
            page.wait_for_selector("#container svg", timeout=10000)
            page.wait_for_timeout(150)

            svg_markup = page.evaluate("""() => {
                const svg = document.querySelector('#container svg');
                return svg ? svg.outerHTML : '';
            }""")
            assert svg_markup.startswith("<svg"), f"Failed SVG render for {name}"

            svg_path = os.path.join(DIAG_DIR, f"{name}.svg")
            with open(svg_path, "w", encoding="utf-8") as f:
                f.write(svg_markup)

            png_path = os.path.join(DIAG_DIR, f"{name}.png")
            page.locator("#container").screenshot(path=png_path)
            print(f"Rendered {name}.svg & {name}.png")

        browser.close()

    # Write docs/diagrams/README.md index
    idx_lines = [
        "# NetGuardian Architecture & Design Diagrams",
        "",
        "All 11 system diagrams are maintained as versioned Mermaid definitions (`.mmd`) and pre-rendered vector/raster assets (`.svg` and `.png`).",
        "",
        "| # | Diagram | Mermaid Source | Vector (SVG) | Raster (PNG) |",
        "| :---: | :--- | :--- | :--- | :--- |",
    ]
    labels = {
        "01_system_architecture": "System Architecture",
        "02_data_flow": "Data Flow Diagram",
        "03_network_topology": "Campus / Lab Network Topology",
        "04_digital_twin_architecture": "Digital Twin Engine Architecture",
        "05_ai_pipeline": "AI Anomaly Detection Pipeline",
        "06_threat_detection_pipeline": "Dual-Layer Threat Detection Pipeline",
        "07_what_if_simulation": "What-If Attack Path & Isolation Flow",
        "08_database_er": "Relational Database Entity-Relationship (ER)",
        "09_use_case": "Role-Based Use Cases (Admin & Analyst)",
        "10_sequence_detection": "End-to-End Detection & Twin Update Sequence",
        "11_deployment": "Authorized Live SPAN Port-Mirror Deployment",
    }
    for i, (key, title) in enumerate(labels.items(), 1):
        idx_lines.append(
            f"| {i} | **{title}** | [`{key}.mmd`]({key}.mmd) | [`{key}.svg`]({key}.svg) | [`{key}.png`]({key}.png) |"
        )
    idx_lines.append("")
    with open(os.path.join(DIAG_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(idx_lines))


if __name__ == "__main__":
    main()
