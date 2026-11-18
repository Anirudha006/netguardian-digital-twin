# Chapter 3: Literature Survey & Technology Background

## 3.1 Existing Monitoring & IDS Paradigms
- **Packet Analyzers (Wireshark / tcpdump):** Provide deep L2–L7 inspection for post-incident forensics, yet overwhelm analysts during continuous monitoring and lack attack-graph reasoning.
- **Signature Intrusion Detection Systems (Snort / Suricata):** Match known malicious byte patterns at line rate; ineffective against novel behavioral anomalies inside encrypted or zero-day traffic unless tuned continually.
- **Commercial SOAR / Breach & Attack Simulation (BAS):** Automate playbooks and attack emulation, often requiring invasive agent deployment and enterprise licensing out of reach for academic security labs.

## 3.2 Digital Twin Modeling in Cybersecurity
Cyber-Physical Digital Twins maintain an algorithmic virtual mirror continuously synchronized with runtime operational telemetry. Using graph theory ($G = (V, E)$), vertices encapsulate asset metadata (criticality, risk, trust, registration state) and structural edges encode physical/VLAN reachability. Unlike static network maps, mutations in runtime state (e.g., an alert elevating device risk or an isolation flag severing switch links) update graph topology dynamically.

## 3.3 Unsupervised Anomaly Detection with Isolation Forest
Network flows exhibit severe class imbalance: >98% of packets follow routine client-server patterns. **Isolation Forest** (`Liu et al., 2008`) isolates outliers by constructing random partition trees where abnormal feature vectors separate near the root (shorter average path length $\mathbb{E}(h(x))$). NetGuardian extends standard Isolation Forest by training **role-specific models** (`endpoint`, `server`, `iot`, `network`, `global`) across **8 flow metadata dimensions**, reducing false alarms caused by differing normal throughput profiles (e.g., an IoT camera vs. a workstation).

## 3.4 Selected Technology Stack
- **Backend API:** Python 3.14 + FastAPI (ASGI) + Pydantic v2 for typed OpenAPI 3.1 contracts.
- **Graph Engine:** `NetworkX` shortest-path BFS and connected-component traversal.
- **ML Runtime:** `scikit-learn` `IsolationForest` + `NumPy` vectorized extraction (`float32`).
- **Database & PDF Engine:** SQLAlchemy ORM + SQLite (with WAL-compatible indexing and audit triggers) + ReportLab PDF generation.
- **Frontend Console:** React 18 + Vite + Lucide icons styled cleanly in a light-themed, accessible UI validated via Playwright and Axe-Core.
