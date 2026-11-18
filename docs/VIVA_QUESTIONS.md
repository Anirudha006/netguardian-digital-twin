# NetGuardian — Comprehensive Viva Voce & Defense Guide (42 Questions)

Prepared for academic project defense, technical viva examinations, and security architecture reviews. Every technical metric, formula, and limitation below matches the verified implementation.

---

## Section 1: Concepts, Problem & System Architecture (Q1–Q7)

### Q1: What is NetGuardian, and what core problem does it solve?
**Answer:** NetGuardian is an **AI-powered defensive Cybersecurity Digital Twin & Telemetry Analytics Platform**. Traditional monitors list flat IP alerts without revealing whether a compromised workstation sits two or three structural hops away from a Crown-Jewel Database, output unexplained outlier scores, and offer no safe sandbox to verify isolation impact. NetGuardian combines passive metadata telemetry, 6 deterministic rules, role-based Isolation Forest scoring with plain-language multipliers, a synchronized `NetworkX` Digital Twin, and hypothetical What-If blast-radius simulation.

### Q2: How is a Cybersecurity Digital Twin different from a static network diagram?
**Answer:** A static diagram (like Visio or draw.io) never updates when network state changes. NetGuardian's Digital Twin (`backend/app/digital_twin/twin_engine.py`) is an active in-memory graph $G=(V,E)$ bidirectionally synchronized with SQLite, storing live operational status (`ONLINE`, `SUSPICIOUS`, `COMPROMISED`, `ISOLATED`, `OFFLINE`), non-circular risk/trust scores, registration status, and two distinct edge types (`structural` vs `observed`). `check_sync_status()` continuously verifies parity between DB and graph (`SYNCHRONIZED` / `OUT OF SYNC`).

### Q3: Why is NetGuardian strictly defensive, with zero offensive payloads?
**Answer:** Safety and ethical design are core constraints. NetGuardian never sends exploit packets, brute-force logins, or denial-of-service floods. Attack-path analysis runs deterministically over structural edges in memory (`HYPOTHETICAL`), making it safe to run on laptops and academic laboratories.

### Q4: Why did you choose FastAPI + React + NetworkX + Scikit-learn?
**Answer:** FastAPI provides async ASGI performance, Pydantic v2 input/output validation, and OpenAPI 3.1 schema generation (`/docs`, `docs/API.md`). Python allows direct in-process integration with `NetworkX` graph traversal and `scikit-learn` `IsolationForest` inference without serialization overhead across language boundaries. React 18 + Vite delivers a fast, light-themed operational console (`>= 768px` tablet responsive).

### Q5: Why enforce a strict Light Theme rather than a "dark hacker" dashboard?
**Answer:** Security operations tools are used continuously by analysts and instructors across projectors and tablets. White/slate surfaces (`#f8fafc`, `#ffffff`), crisp dark typography (`#0f172a`), semantic severity badges, axis units, patterns, and `Show as table` toggles maximize readability and WCAG accessibility.

### Q6: What are the four explicit provenance tags used across telemetry and UI?
**Answer:**
1. `SIMULATED` — deterministically synthesized background traffic or lab devices.
2. `OBSERVED` — flows or unregistered hosts originating from passive packet inspection / observed injection.
3. `DETECTED` — security alerts raised by Layer 1 rules or Layer 2 Isolation Forest.
4. `HYPOTHETICAL` — non-destructive What-If lateral attack paths and simulated isolation states.

### Q7: How does NetGuardian prevent `SIMULATED` test traffic from contaminating `OBSERVED` monitoring reports?
**Answer:** Both `traffic_records.data_source` and `devices.device_source` store origin metadata explicitly (`SIMULATED` vs `OBSERVED`). Analytics and Reports expose a global filter (`All`, `Simulated`, `Observed`) enforced server-side in SQL `WHERE` clauses, and reports display prominent banners disclosing source composition.

---

## Section 2: Telemetry Collection & Live Capture Boundaries (Q8–Q13)

### Q8: How does Simulation Mode maintain reproducibility for demos and tests?
**Answer:** `traffic_generator.py` uses explicit `random.Random(seed)` PRNG seeding alongside realistic micro-jitter on packet sizes and flow durations. Passing identical seeds yields identical generated flows, alerts, risk scores, and health trajectories (`100% -> 80% -> 90%`), verified across back-to-back demo reset runs.

### Q9: What privacy guarantee governs Live Monitoring Mode?
**Answer:** `backend/app/collector/live_collector.py` enforces a strict **Zero-Payload Invariant**: only Layer 3/4 header metadata (`src_ip`, `dst_ip`, `src_port`, `dst_port`, `protocol`, `packet_count`, `bytes`, `timestamp`) is extracted. Application payloads, HTTP cookies, and credentials are never inspected or persisted to disk.

### Q10: What happens if Live Mode is toggled without raw socket permissions or Npcap?
**Answer:** `LivePacketCollector` probes driver/capability availability safely. If missing, `/api/collector/live-toggle` gracefully refuses live capture, displays a friendly diagnostic notice (*"Live packet monitoring is unavailable. Switching to Simulation Mode."*), and keeps the platform running cleanly in Simulation Mode without crashing.

### Q11: Was Live Mode verified against physical LAN switch traffic in automated CI?
**Answer:** Honestly: **No.** Automated CI verifies `live_collector.py` (`97%` module coverage) using synthetic binary IPv4/TCP frames and mocked driver/permission failures for deterministic repeatability. Physical wire validation requires running `scripts/live_selftest.py` locally with Npcap (Windows) or Linux `cap_net_raw,cap_net_admin` on an authorized interface.

### Q12: How should NetGuardian be wired physically to monitor a real university lab?
**Answer:** Out-of-band via a **Managed Switch SPAN / Port Mirror** (`docs/DEPLOYMENT_PLAN.md`): a dedicated monitoring host (workstation or optional Raspberry Pi 4/5 with USB-3 NIC) receives one-way mirrored TX/RX traffic on an unaddressed promiscuous capture NIC (`eth1`), while serving the console over an isolated management NIC (`eth0`), with written network authorization.

### Q13: Why cap SQLite telemetry retention (`MAX_TRAFFIC_RECORDS=50000`)?
**Answer:** Unbounded SQLite growth degrades query responsiveness on single-node academic laptops. Enforcing a rolling `50,000`-row retention cap alongside compound indexes (`(data_source, timestamp)`, `(source_ip)`, `(protocol)`) keeps SQL analytics fast while preserving dense short-term telemetry.

---

## Section 3: Machine Learning, XAI & Honest Limits (Q14–Q21)

### Q14: Why choose unsupervised Isolation Forest instead of supervised classification (Random Forest / Neural Net)?
**Answer:** Real networks overwhelmingly carry normal flows (>98%) with scarce labeled attack samples, especially for novel zero-day scanning or insider anomalies. Isolation Forest requires no attack labels during baseline fitting and isolates sparse outliers via shorter random tree paths.

### Q15: What is the mathematical intuition behind Isolation Forest?
**Answer:** Anomalies are "few and different," so recursive random attribute-value splits separate an outlier near the tree root (short path length $h(x)$). Normalized via BST average path length $c(n)$, $s(x, n) = 2^{-\mathbb{E}(h(x))/c(n)}$ approaches $1.0$ for extreme outliers and stays below $0.5$ inside dense normal clusters.

### Q16: What 8 standardized features feed the AI pipeline?
**Answer:** `feature_extractor.py` extracts: `packet_count`, `bytes`, `connection_count`, `connection_duration`, `unique_destination_ports`, `unique_destination_ips`, `failed_connections`, and `traffic_rate` (`bytes / max(0.001, duration)`).

### Q17: Why partition models by device role (`endpoint`, `server`, `iot`, `network`, `global`)?
**Answer:** Normal behavior varies dramatically by hardware role: an Application Server legitimately serves dozens of incoming client sessions, whereas an IoT camera communicates steadily with one NVR host. Training separate role models (`contamination=0.02`, `random_state=42`) prevents server bursts from causing false positives while preserving high sensitivity on endpoints.

### Q18: How does NetGuardian calibrate model scores and confidence tiers?
**Answer:** Outliers (`decision_function < 0` or dimensional boundary violation) map linearly into $[0.60, 0.95]$; inliers map into $[0.08, 0.45]$. Scores $\ge 0.58$ flag `ANOMALOUS`, displayed as `High` ($\ge 0.75$), `Medium` ($0.55–0.749$), or `Low` ($< 0.55$) confidence.

### Q19: How does Explainable AI (XAI) avoid "black-box" alerts?
**Answer:** `explainer.py` compares each flow's 8 features directly against `ROLE_BASELINES` (e.g., `bytes` baseline `14,000` for endpoints) to generate concrete plain-language bullets (such as *"Traffic is 9.2× above baseline"* or *"Contacted 17 unique ports in short window"*).

### Q20: Why require two consecutive anomalous windows for AI-only alerts?
**Answer:** Transient micro-bursts (such as a browser update check) can trigger a single-tick statistical spike. Requiring an AI-only anomaly (`score >= 0.75`) to persist across 2 consecutive sliding evaluation windows cuts false-positive alert fatigue dramatically without delaying Layer 1 deterministic rules.

### Q21: Can Isolation Forest prove an attack occurred? What are its validation metrics and false-positive / false-negative blind spots?
**Answer:** **No.** NetGuardian explicitly surfaces an advisory disclaimer on dashboards, Threat modals, Settings model card, and PDF reports: **an anomaly is a statistical deviation from learned baseline, not proof of an attack.** On the synthetic validation benchmark (2,250 samples: 2,000 normal, 250 anomalous), the model achieves **94.9% precision**, **67.6% recall**, and **79.0% F1-score** (TP: 169, FP: 9, TN: 1,991, FN: 81). The 67.6% recall reflects a deliberate operational tradeoff: prioritizing high precision (94.9%) and near-zero false alarms (9 FP out of 2,000 normal samples = 0.45% FPR) to prevent analyst alert fatigue, with an observed trade-off where low-entropy, slow-and-low anomalies (FN: 81) require Layer 1 deterministic signatures rather than unsupervised ML alone. Large legitimate OS updates or backups can trigger false positives, while slow, low-volume encrypted C2 traffic over port 443 mimics normal density (false negatives).

---

## Section 4: Digital Twin, Scoring Math & What-If Simulation (Q22–Q29)

### Q22: What three mathematical guarantees protect Device Risk & Trust scoring (`health_calculator.py`)?
**Answer:**
1. **Zero baseline risk:** Healthy online registered devices start at `0.0` risk regardless of criticality (criticality scales event impact, not resting risk).
2. **Zero double counting:** Each active alert (`NEW`/`INVESTIGATING`) contributes once (`Base Impact × Criticality Multiplier`); secondary flags (`SUSPICIOUS` status) do not add extra penalty points for the same alert.
3. **Zero circular dependency:** Risk depends solely on active alerts and device state (`OFFLINE +10.0`, `Rogue +20.0`, `Isolated -10.0`). Trust derives strictly one-way as $\text{Trust} = \max(0, \min(100, \text{Base Trust} - \text{Risk Score}))$, making repeated recalculations idempotent.

### Q23: How is the Network Health Score calculated and clamped?
**Answer:** Starting from `100.0`, deductions accumulate across 5 signal categories (Active Threats: Critical `15.0`, High `10.0`, Medium `5.0`, Low `2.0`; Compromised/Suspicious/Isolated-Unregistered devices: `15.0`/`10.0`/`10.0`; High-Risk nodes `>=70`: `8.0`; Non-isolated anomalous flows: `2.5`; Offline devices: `10.0`/`6.0`/`3.0`), clamped cleanly inside $[0.0, 100.0]$ with explicit breakdown explanations.

### Q24: Why does Network Health recover to 90% instead of 100% at Step 12 after isolating `Rogue-Laptop-99`?
**Answer:** Isolating the rogue laptop transitions its alerts to `CONTAINED`, silences its synthetic flows (`0` anomaly penalty), cuts Twin reachability to `0`, and applies `-10.0` pts device risk credit (reducing rogue risk to `10.0`). However, because an unregistered physical host still sits in network inventory (`is_registered=False`), `health_calculator.py` retains a transparent `10.0` pt penalty (`100 - 10 = 90.0`, labeled *"Path Interrupted & Risk Reduced"*) until an Admin physically disconnects and removes it.

### Q25: How do you ensure documentation (`docs/METHODOLOGY.md`) never drifts out of sync with scoring code?
**Answer:** An automated pytest verification test (`test_methodology_matches_code_constants` in `test_phase10.py`) inspects live Python constants and source functions (`health_calculator`, `DigitalTwinEngine`, `ROLE_BASELINES`, `FEATURE_NAMES`, `settings`) and fails immediately if any weight or threshold diverges from `docs/METHODOLOGY.md`.

### Q26: Why traverse only `structural` links during What-If attack simulation?
**Answer:** Dynamic `observed` edges only reflect connections active during the most recent seconds. An attacker compromising a workstation leverages **structural physical/VLAN reachability** (`Workstation -> Switch -> Server -> Database`) even if no application session happened to be open right then. Filtering `Internet`, `OFFLINE`, and `ISOLATED` nodes models true internal lateral reachability.

### Q27: What is the exact Weighted Path Risk formula in `twin_engine.py`?
**Answer:**
$$\text{Simulated Path Risk} = 0.30 \times R_{\text{source}} + 0.35 \times C_{\text{target}} + 0.15 \times H_{\text{proximity}} + 0.20 \times T_{\text{avg}}$$
where $C_{\text{target}} \in \{95, 70, 45, 20\}$ (Critical/High/Medium/Low), $H_{\text{proximity}} = \max(0, 100 - 20 \times (\text{hops} - 1))$, and $T_{\text{avg}}$ is mean node trust along path $P$. Score bands map to `LOW` (`<30`), `MEDIUM` (`30–54.9`), `HIGH` (`55–79.9`), and `CRITICAL` (`>=80`).

### Q28: In the 12-Step Demo, what attack path is computed and what happens on Simulated Isolation?
**Answer:** Step 10 calculates the 3-hop path `Rogue-Laptop-99 → Switch → Server → Database` reaching a Critical Asset (Database) with Path Risk `80.25` (`CRITICAL`, labeled `HYPOTHETICAL`). Step 11–12 Simulated Isolation marks links inactive in the Digital Twin so reachable targets drop from `11` to `0` and Path Risk drops from `80.25` to `0.0` (`SIMULATED ACTION` — no physical switch hardware modified), while Network Health recovers to `90.0%` ("Risk reduced").

### Q29: How does topology layout scale cleanly from 12 devices up to 100+ hosts?
**Answer:** `TopologyGraph.jsx` organizes hierarchy levels vertically (`Internet -> Router -> Switch -> Endpoints/Servers -> Database`) and wraps dense endpoint tiers across dynamic multi-column grids with calculated node spacing and pan/zoom Fit controls, verified visually in Playwright at 100 nodes with zero overlaps.

---

## Section 5: Rule Engine, Analytics & Reporting (Q30–Q35)

### Q30: Which 6 rules run in Layer 1 (`rule_engine.py`)?
**Answer:** `UNKNOWN_DEVICE` (`0.95`), `PORT_SCAN` (`>=15` unique ports in 60s, `0.92`), `TRAFFIC_ANOMALY` (`>=3.0x` baseline or `500KB`, `0.88`), `SUSPICIOUS_OUTBOUND` (`4444/6667/1337/31337/21/23`, `0.90`), `CRITICAL_ASSET_ACCESS` (direct connection to Database not from App Server, `0.96`), and `FAILED_AUTH` (`>=5` failures in 30s, `0.91`).

### Q31: How does NetGuardian prevent alert flooding when an attack spans multiple ticks?
**Answer:** `create_or_update_alert()` keys open alerts (`NEW` or `INVESTIGATING`) by `(event_type, source_device)`. Repeated detections increment `occurrence_count` and update `last_seen` on the single existing `Alert` and `SecurityEvent` rather than inserting hundreds of identical rows.

### Q32: Why aggregate analytics charts via server-side SQL rather than sending raw rows to React?
**Answer:** Sending 50,000 raw traffic JSON objects to the browser causes heavy network serialization, UI freezing, and excess client memory. Computing `GROUP BY` time-bins, protocol sums, risk bands, and top talkers directly in SQL keeps `/api/analytics` below ~80–90 ms p95 even at 50,000 rows while returning tiny JSON payloads.

### Q33: How does Analytics support non-color-only visual accessibility?
**Answer:** Every Recharts visualization uses light-theme high-contrast strokes, explicit axis labels with units, interactive tooltips, direct value/legend cues, and a keyboard-focusable **"Show as table"** toggle exposing exact numerical counts to screen readers and keyboard users.

### Q34: What sections are included in the NetGuardian Security Report and PDF export?
**Answer:** All 11 required sections: Reporting Period & Mode Notice, Network Overview & Health Breakdown formula table, Devices Inventory, Traffic Summary, Security Events, AI Anomalies, High-Risk Devices, Critical Assets, Simulated Attack Paths (`HYPOTHETICAL`), Recommendations, and Conclusion with the methodological limitation disclaimer (`"anomalies are not proof of attacks"`). Export uses ReportLab `NumberedCanvas` rendering multi-page PDFs with `"Page X of Y"` footers and logs every export in `audit_logs`.

### Q35: What happens if a route like `/api/alerts/events` collides with `/api/alerts/{alert_id}` in FastAPI?
**Answer:** Earlier in development, `/{alert_id}` (expecting an integer) shadowed `/events`, returning `422 Unprocessable Entity`. Moving static paths (`/events`, `/threats/events`) above `/{alert_id}` resolved it permanently and is guarded by automated endpoint tests.

---

## Section 6: Security Hardening, Verification & Deployment (Q36–Q42)

### Q36: How are passwords stored and migrated safely?
**Answer:** Passwords use salted `PBKDF2-HMAC-SHA256` at `600,000` iterations (`secrets.token_hex(16)` salt) verified via constant-time `secrets.compare_digest`. Legacy 100k hashes remain readable and transparently upgrade (`needs_rehash`) on next login. Production mode refuses startup if default demo passwords or JWT keys remain set.

### Q37: Why support both `HttpOnly` session cookies + CSRF tokens and `Authorization: Bearer` headers?
**Answer:** Browser sessions store the JWT inside an `HttpOnly`, `SameSite=Strict` cookie (`ng_session`) so JavaScript (and potential XSS payloads) cannot read the token; double-submit validation verifies `X-CSRF-Token` matches `ng_csrf` on `POST/PUT/PATCH/DELETE`. Automated scripts and Swagger/API clients may alternatively pass explicit `Authorization: Bearer <token>`.

### Q38: How is brute-force login rate limiting protected from IP header spoofing?
**Answer:** Attackers often rotate random `X-Forwarded-For` headers to bypass naive IP rate limiters. NetGuardian tracks `(normalized_username, request.client.host)` and ignores `X-Forwarded-For` unless `request.client.host` matches an administrator-configured `TRUSTED_PROXIES` allowlist (empty by default).

### Q39: How are audit logs protected from retroactive tampering?
**Answer:** In addition to write-once service methods, `backend/app/main.py` creates SQLite triggers `audit_logs_prevent_update` and `audit_logs_prevent_delete` (`RAISE(ABORT, ...)`), making `UPDATE` and `DELETE` fail at the database engine level.

### Q40: What prevents Stored XSS if an attacker embeds `<script>` or `<img onerror=...>` inside a device name?
**Answer:** XSS prevention in the UI is fundamentally achieved by React's context-aware JSX string-escaping engine. When user-supplied device names or search terms containing `<script>` or `<img onerror=...>` are rendered in the DOM, React writes text nodes via `document.createTextNode` rather than raw HTML markup. Browser engines treat the payload strictly as inert text, so `window.__xss` remains `undefined` (as verified in our Playwright tests). The backend FastAPI CSP header (`default-src 'self'; script-src 'self'; object-src 'none'`) provides defense-in-depth on HTTP API responses. Note that FastAPI's CSP middleware covers backend API responses only; in production deployments, an enterprise reverse-proxy (e.g., Nginx or Caddy) is required to serve the frontend SPA `index.html` with CSP headers (and in local development, Vite dev server is configured with matching `server.headers`).

### Q41: How do tests avoid mutating the developer's local `netguardian.db`?
**Answer:** `backend/tests/conftest.py` redirects `DATABASE_URL` to fresh temporary SQLite files (`ng_pytest_api_*.db` and `ng_pytest_pw_*.db`) before importing application sessions and cleans them up after execution. SHA256 hashes of root `netguardian.db` and `backend/netguardian.db` before and after running the entire test suite remain bit-for-bit identical.

### Q42: What are the key limitations you would highlight honestly to an external auditor?
**Answer:**
1. Synthetic campus corpus baseline requires site-specific retraining before enterprise deployment.
2. Metadata-only L3/L4 collection cannot inspect encrypted Layer-7 payloads.
3. Simulated isolation does not configure real switch ACLs (requires human operator action in Phase 1).
4. Live hardware packet capture (`LIVE` mode) was tested via synthetic binary frames and mocks in CI, requiring manual verification via `scripts/live_selftest.py` on physical SPAN hardware.
