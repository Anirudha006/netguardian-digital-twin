# NetGuardian — 5-Minute Live Presentation & Campus Network Demo Script

**Target Duration:** ~4 minutes 45 seconds (10 concise segments + live interactive click-through).  
**Key Framing Rule:** Every metric cited here reflects the live engine behavior implemented in NetGuardian — zero exaggerated claims, clear provenance (`SIMULATED`, `OBSERVED`, `DETECTED`, `HYPOTHETICAL`), and honest statement of limits.

---

## Segment 1: Hook & Campus-Network Story (0:00 – 0:30)
> *"Imagine a quiet university campus subnet running smoothly at 100% health: 12 known devices — an edge Router, Core Switch, lab workstations, a printer, an IoT camera, an application Server, and behind it a Crown-Jewel student/research Database.*
> *Suddenly, an unregistered laptop plugs into a lab port. Perimeter firewalls don't stop east-west scans inside the switch. And if you try blocking or pentesting blindly on live equipment, you risk taking down shared lab services.*
> *That is why we built **NetGuardian** — an AI-powered defensive Digital Twin for network security: **See your network. Understand the risk. Simulate the threat. Protect the system.**"*

---

## Segment 2: Problem & Three Gaps Solved (0:30 – 1:00)
> *"Conventional lab monitors leave operators with three gaps:*
> *1. **Topological Blindness:** Flat IP alert logs do not tell you which host can reach the Crown-Jewel Database in two or three hops.*
> *2. **Black-Box AI Scores:** Statistical detectors often output a number without explaining which traffic feature deviated or why.*
> *3. **Unsafe Remediation Testing:** Analysts lack a safe dry-run space to prove whether isolating a laptop actually breaks lateral attack paths before touching real switch ports."*

---

## Segment 3: Four-Layer Architecture & Safety Boundary (1:00 – 1:35)
> *"NetGuardian solves this strictly defensively across four layers:*
> *- **Telemetry Collection:** Operates in deterministic **Simulation Mode** by default, or **Authorized Live Mode** collecting strictly passive Layer 3/4 header metadata — zero payloads are ever stored.*
> *- **Dual-Layer Detection:** Combines 6 deterministic rules with a **Role-Based Isolation Forest** over 8 standardized flow features (`packet_count`, `bytes`, `connection_count`, duration, unique ports/IPs, failed handshakes, rate).*
> *- **Synchronized Digital Twin:** Mirrors SQLite inventory and edges into an in-memory **NetworkX** graph.*
> *- **Light-Theme Ops Console:** A clean, tablet-responsive (`>= 768px`) React console with explainable tooltips (`What does this mean?`), SQL-aggregated analytics, and PDF reports."*

---

## Segment 4: Live Demo Walkthrough — Steps 1 to 6 (Detection) (1:35 – 2:35)
*(Click **Start Demo** in the top navigation bar or inside the **Help** page.)*
> *"Let's walk through our **12-Step Guided Demo** on the live engine:*
> *- **Steps 1–2:** All 12 baseline campus hosts are online at **100% Network Health** and normal background traffic produces zero false alerts.*
> *- **Step 3:** An unregistered host — `Rogue-Laptop-99` (`192.168.1.199`) — joins the Switch, immediately tagged `OBSERVED` and unregistered.*
> *- **Steps 4–5:** The laptop probes 17 service ports. Rule `RULE-02` fires a `HIGH`-severity `PORT_SCAN` alert.*
> *- **Step 6:** Layer 2 evaluates the 8-feature vector in the Endpoint Isolation Forest, flagging score **0.88 (High confidence)** with plain-language reasons — while explicitly reminding analysts that statistical anomalies are advisory signals, not proof of an attack."*

---

## Segment 5: Dashboard, Explainable Risk & Digital Twin — Steps 7 to 8 (2:35 – 3:15)
> *"Switching to the **Dashboard** and **Digital Twin** views:*
> *- At Step 4, multi-port reconnaissance drops Network Health to **57.5%**; by Step 5, rule detection of the port scan drops health to **27.5% (CRITICAL)**, and by Step 7 to **19.5%**, while the Digital Twin highlights `Rogue-Laptop-99` in pulsing amber.*
> *- Opening the Device Drawer reveals non-circular, zero-double-counting arithmetic: Active Threat (+25 pts) plus Rogue Unregistered Identity (+20 pts), with Trust derived one-way as `Base Trust − Risk`."*

---

## Segment 6: What-If Attack Simulation & Isolation — Steps 9 to 12 (3:15 – 4:10)
> *"Next, we open **Simulation (What-If)** on `Rogue-Laptop-99`:*
> *- **Steps 9–10:** Traversing structural links (`Internet`, `OFFLINE`, and `ISOLATED` nodes excluded), the twin identifies a 3-hop path reaching 1 critical asset (Database): `Rogue-Laptop-99 → Switch → Server → Database`, scored at **80.2 (CRITICAL)** and labeled **HYPOTHETICAL**.*
> *- **Steps 11–12:** Clicking **Simulate Isolation** severs graph edges strictly in memory. Path Risk drops from **80.2 to 0.0**, reaching 0 assets.*
> *- Notice our honest accounting: `Rogue-Laptop-99` risk drops and Network Health recovers to **90.0% ("Risk reduced")** — not falsely back to 100% — because an unregistered physical host remains plugged into the campus subnet until an Admin physically removes and decommissions it."*

---

## Segment 7: Analytics, PDF Report, Limitations & Close (4:10 – 4:50)
> *"Finally, on **Analytics** and **Reports**, every chart runs server-side SQL aggregation with `15m / 1h / All Data` windows, separates `SIMULATED` vs `OBSERVED` provenance, offers a `Show as table` accessibility toggle, and exports an **11-section PDF Security Report** logged to append-only SQLite audit triggers.*
> *We also remain transparent on limits: live capture on physical Npcap/Linux hardware requires operator authorization and was mocked in automated CI tests, while Isolation Forest serves strictly as an advisory detector.*
> *Thank you — I'm ready for questions or any live walkthrough step you would like to inspect."*
