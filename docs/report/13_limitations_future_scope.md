# Chapter 13: Limitations and Future Scope

## 13.1 Current System Limitations
To maintain academic rigor and operational transparency, eight architectural constraints are explicitly documented:
1. **Synthetic Baseline Calibration:** Default Isolation Forest models train on a synthetic campus corpus (`v1`); enterprise rollouts require capturing clean site-specific normal traffic before relying on anomaly sensitivity.
2. **Metadata-Only Visibility (No DPI):** Intentional omission of Layer-7 payload inspection prevents detection of malicious commands encapsulated inside normal-volume TLS (`443`) sessions.
3. **Fixed Rule Window Constraints:** Default sliding thresholds (`PORT_SCAN_THRESHOLD=15` in 60s, `TRAFFIC_ANOMALY_THRESHOLD=3.0x`) miss ultra-slow multi-hour reconnaissance and can fire on legitimate software updates.
4. **Live Hardware Not Tested in Automated CI:** Automated test suites validate `live_collector.py` with synthetic raw IPv4/TCP frames and permission-fallback mocks (`97%` module coverage); physical Npcap/SPAN hardware capture requires manual on-site validation with `scripts/live_selftest.py`.
5. **Advisory AI Boundary & 67.6% Recall Tradeoff:** Statistical anomaly scores identify distribution outliers rather than definitive compromise, necessitating analyst validation. On the synthetic benchmark dataset, the Isolation Forest ensemble achieves 94.9% precision, 79.0% F1-score, and 67.6% recall (TP: 169, FP: 9, TN: 1,991, FN: 81). This calibration prioritizes high precision and near-zero false alarms (0.45% FPR) to prevent analyst alert fatigue, with an observed trade-off where subtle, low-entropy anomalies require Layer 1 deterministic rule detection rather than unsupervised ML alone.
6. **In-Memory Isolation Boundary:** Simulated isolation updates the Digital Twin graph and database flags safely without issuing physical ACL/VLAN configuration changes to switches.
7. **Single-Node SQLite Capacity:** Retaining up to `50,000` rows in SQLite fits lab/campus demonstrations; multi-gigabit enterprise spans require PostgreSQL/TimescaleDB.
8. **Broadcast L2 Spoofing Scope:** ARP/MAC spoofing without switch DHCP-snooping or 802.1X feeds is observable only indirectly via inventory mismatch or anomalous flow bursts.

## 13.2 Future Scope Roadmap
- **Phase 2 (Controlled Lab & SPAN Validation):** Deploy on an authorized university lab switch mirror (dedicated workstation or Raspberry Pi 4/5 edge collector) to gather multi-week clean campus baselines and benchmark false-positive rates under real student traffic.
- **Phase 3 (Sequential Deep Learning & Distributed Storage):** Add autoencoder / sequence modeling to catch slow low-volume exfiltration, paired with PostgreSQL + Redis time-series streaming.
- **Phase 4 (Human-Gated SOAR & Federation):** Build optional signed NETCONF/RESTCONF switch-quarantine adapters gated behind explicit two-person Admin approval, multi-subnet federated Digital Twins, and STIX/Syslog SIEM export.
