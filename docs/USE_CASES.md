# NetGuardian Role-Based Use Cases (Admin & Security Analyst)

NetGuardian separates capabilities cleanly between **Administrator (`ADMIN`)** and **Security Analyst (`ANALYST`)** roles enforced server-side via JWT claims (`require_admin`, `require_analyst_or_admin`) and reflected in UI controls.

---

## Part A: Administrator (`ADMIN`) Use Cases — 8 Core Flows

| ID | Use Case | Primary Endpoint(s) | Preconditions & Actor Goal | Expected Outcome & Audit Trail |
| :--- | :--- | :--- | :--- | :--- |
| **ADM-01** | **Provision & Manage User Accounts** | `GET /api/auth/users`<br>`POST /api/auth/users` | Admin opens Profile/Users panel to onboard a new SOC analyst or admin. | Password hashed via salted PBKDF2-HMAC-SHA256 (600,000 iterations); complexity validated; immutable `audit_logs` record written (`USER_CREATE`). |
| **ADM-02** | **Enroll Trusted Inventory Device** | `POST /api/devices` | Admin registers a new legitimate server or workstation (`is_registered=True`, criticality tier). | Device persisted cleanly with baseline `0.0` risk, synchronized automatically into Digital Twin (`NetworkX`), audit-logged. |
| **ADM-03** | **Decommission / Remove Rogue or Retired Host** | `DELETE /api/devices/{device_id}` | After physically unplugging an unauthorized laptop (e.g., after demo/incident), Admin deletes the inventory entry. | Host removed cleanly, Digital Twin resynchronized, Network Health residual unregistered penalty (`-10.0` pts) clears back toward `100%`. |
| **ADM-04** | **Tune Detection Engine Thresholds** | `GET /api/settings`<br>`PATCH /api/settings` | Admin adjusts `port_scan_threshold`, `traffic_anomaly_threshold`, `failed_auth_threshold`, or session timeout on Settings page. | Persisted in `system_settings`; immediately used by `RuleDetectionEngine.get_threshold()` and logged in `audit_logs`. |
| **ADM-05** | **Switch Between Simulation & Live Mode** | `POST /api/collector/live-toggle` | Admin toggles `LIVE` metadata-only capture on an authorized NIC/interface (or switches back to `SIMULATION`). | Updates collector state & `SYSTEM_MODE`; warns Analyst/Admin in Settings that Live Mode applies only to authorized networks. |
| **ADM-06** | **Verify System Diagnostics & Model Card** | `GET /api/settings/status`<br>`GET /api/settings/ai-model-info` | Admin inspects live health of Backend, SQLite DB, AI Isolation Forest, Digital Twin sync state, and Collector. | Displays real subsystem probes, training sample count, validation precision/recall, and model disclaimer. |
| **ADM-07** | **Inspect Immutable Audit Logs** | `GET /api/settings/audit-logs` | Admin audits who modified settings, exported reports, rotated passwords, or isolated hosts. | Chronological append-only trail protected at DB layer by SQLite `BEFORE UPDATE` and `BEFORE DELETE` abort triggers. |
| **ADM-08** | **Reset Guided Demo / Lab Baseline** | `POST /api/simulation/demo/reset` | Admin restores clean 12-device baseline after running classroom/viva scenarios or stress injections. | Clears transient alerts, simulation runs, and rogue devices; restores 12 clean baseline hosts and `100% HEALTHY` Twin state. |

---

## Part B: Security Analyst (`ANALYST`) Use Cases — 5 Core Flows

| ID | Use Case | Primary Endpoint(s) | Preconditions & Actor Goal | Expected Outcome & Audit Trail |
| :--- | :--- | :--- | :--- | :--- |
| **ANA-01** | **Monitor Dashboard Health & Triage Alerts** | `GET /api/dashboard`<br>`GET /api/alerts`<br>`PATCH /api/alerts/{id}` | Analyst reviews Open Threats, AI anomaly explanation (*"Why was this flagged?"*), and updates status (`INVESTIGATING` -> `CONTAINED` / `RESOLVED` / `FALSE_POSITIVE`). | De-duplicated alert transitioned cleanly, device risk/trust recomputed without double-counting, audit log updated. |
| **ANA-02** | **Investigate Devices & Digital Twin Links** | `GET /api/devices/{id}/risk-breakdown`<br>`GET /api/digital-twin/topology` | Analyst clicks a highlighted node in Digital Twin or Network Map to inspect IP, MAC, Risk/Trust breakdown factors, and structural vs observed edges. | Slide-out Device Drawer reveals exact additive risk factors and plain-language *"What does this mean?"* guidance. |
| **ANA-03** | **Execute Safe What-If Blast-Radius Simulation** | `POST /api/simulation/what-if`<br>`GET /api/simulation/runs` | Analyst selects a suspicious or high-risk host in Simulation Studio to trace hypothetical lateral paths toward Crown-Jewel Database. | Computes reachable nodes, hop count, weighted Path Risk (`0–100`), prioritized critical-asset chain, and hardening recommendations (`HYPOTHETICAL`). |
| **ANA-04** | **Trigger & Verify Simulated Containment** | `POST /api/simulation/isolate`<br>`POST /api/simulation/restore/{id}` | Analyst tests quarantining a suspicious host (`Rogue-Laptop-99`) to confirm attack path severance before requesting physical switch action. | Cuts twin links (`0` reachable targets), silences rogue flows, transitions open alerts to `CONTAINED`, applies `-10.0` pts risk containment credit (`SIMULATED ACTION`). |
| **ANA-05** | **Analyze Filtered Telemetry & Export PDF Report** | `GET /api/analytics`<br>`GET /api/reports/summary`<br>`GET /api/reports/export-pdf` | Analyst selects time window (`15m`, `1h`, `All`) & telemetry source (`SIMULATED` / `OBSERVED`), inspects 7 accessible charts/tables, and downloads the 11-section Security Report PDF. | Server-side SQL aggregation prevents browser overload; PDF download generated cleanly and logged in `audit_logs` (`REPORT_EXPORT`). |
