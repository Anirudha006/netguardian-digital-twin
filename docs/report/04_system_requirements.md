# Chapter 4: System Requirements & Feasibility

## 4.1 Functional Requirements
1. **Inventory & Topology Visualization:** Track devices by IP, MAC, device type, OS, criticality (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`), registration flag, and isolation status; display interactive node topology.
2. **Traffic Ingestion & Provenance:** Synthesize seed-deterministic simulated traffic (`SIMULATED`) or collect authorized Layer 3/4 passive packet headers (`OBSERVED`).
3. **Rule + ML Threat Detection:** Detect unknown devices, port scans, traffic spikes, brute-force auth failures, suspicious outbound ports, and unauthorized direct database access; attach explainable Isolation Forest scores and plain-language deviation bullets.
4. **Risk, Trust & Health Computation:** Provide idempotent, factorized breakdown explanations (`calculate_device_risk_breakdown`, `calculate_network_health`).
5. **What-If & Isolation Simulation:** Compute hypothetical lateral attack paths and demonstrate non-destructive containment (`0` reachable targets).
6. **Analytics & Reporting:** Aggregate telemetry via server-side SQL `GROUP BY` queries across `15m`, `1h`, and `All Data` windows; export an 11-section PDF and print-friendly HTML Security Report.
7. **Governance, Help & Guided Demo:** Role-restricted configuration (`ADMIN` vs `ANALYST`), immutable `audit_logs`, in-app `Help` page, glossary tooltips, and 12-step interactive demo.

## 4.2 Non-Functional Requirements
- **Performance:** All analytics and simulation APIs respond comfortably below interactive latency budgets (`< 500 ms` p95 at 100 devices / 50,000 traffic rows).
- **Security:** Salted PBKDF2-HMAC-SHA256 (`600,000` iterations), JWT expiration (`ACCESS_TOKEN_EXPIRE_MINUTES`), HttpOnly/SameSite cookies + CSRF headers, strict CSP (`default-src 'self'`), XSS output encoding, SQLAlchemy parameterized queries, and trigger-enforced append-only `audit_logs`.
- **Responsiveness & Accessibility:** Light theme only, keyboard `:focus-visible` focus rings, tabular chart fallbacks (`Show as table`), and clean single-column/grid flow at `768px` tablet width.

## 4.3 Hardware & Software Environment
- **Development / Lab Host:** Quad-core CPU, 8 GB RAM, Windows 10/11 or Linux (Ubuntu/Debian), Python `3.10–3.14`, Node.js `v18+`.
- **Optional Live Capture Dependencies:** `scapy` + **Npcap** (Windows, WinPcap API-compatible mode) or Linux `cap_net_raw,cap_net_admin` capabilities, connected to an authorized switch SPAN port.
