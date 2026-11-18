# Chapter 2: Problem Statement and Objectives

## 2.1 Problem Statement
Small-to-medium network operators and cybersecurity learners commonly rely on isolated packet capture tools (such as `tcpdump` or Wireshark) or disjointed firewall syslog feeds. Three core deficiencies persist:
1. **Absence of Topological Context:** Raw flow records fail to quantify multi-hop reachability between a suspicious edge device (`192.168.1.199`) and protected infrastructure (`192.168.1.21`).
2. **Opaque & Circular Scoring Models:** Ad-hoc risk metrics often double-count single events across status flags or create circular dependencies between device risk and trust scores.
3. **Lack of Safe Pre-Action Simulation:** Operators have no non-destructive method to verify whether isolating a compromised endpoint interrupts all lateral attack paths before issuing physical network changes.

## 2.2 Project Objectives
The design and implementation of NetGuardian fulfill six measurable engineering objectives:
1. **Synchronized Digital Twin Topology:** Construct an in-memory `NetworkX` graph distinguishing verified `structural` infrastructure wiring from ephemeral `observed` traffic edges with explicit DB synchronization verification (`SYNCHRONIZED` / `OUT OF SYNC`).
2. **Dual-Layer Threat Detection with De-duplication:** Combine 6 deterministic heuristics (`RuleDetectionEngine`) with role-partitioned unsupervised `IsolationForest` anomaly scoring (`RoleBasedAnomalyDetector`), de-duplicating open alerts by `(event_type, source_device)`.
3. **Explainable, Non-Circular Scoring:** Guarantee zero baseline risk on healthy nodes, zero double counting per event, strict one-way Trust derivation (`Trust = max(0, min(100, Base Trust - Risk Score))`), and plain-language feature multipliers in AI alerts.
4. **Safe What-If Simulation & Simulated Isolation:** Trace structural lateral paths without generating real attack packets, rank critical-asset paths using weighted Path Risk (`0.30*SrcRisk + 0.35*TgtCrit + 0.15*Hops + 0.20*AvgTrust`), and prove containment (`0` reachable targets) via simulated graph edge severance.
5. **Provenance Isolation (`SIMULATED` vs `OBSERVED`):** Tag all traffic records and devices by origin so server-side SQL analytics and 11-section executive PDF reports never misrepresent simulated scenarios as live observed incidents.
6. **Production-Style Security & Accessibility:** Implement PBKDF2 (`600,000` iterations), JWT + HttpOnly cookies + CSRF protection, strict CSP headers, immutable `audit_logs`, light-theme tablet-responsive UI (`>= 768px`), and verifiable automated test coverage.
