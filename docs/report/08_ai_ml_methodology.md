# Chapter 8: AI/ML & Rule Detection Methodology

## 8.1 Dual-Layer Detection Pipeline
NetGuardian combines deterministic signatures (Layer 1) with role-aware unsupervised statistical anomaly detection (Layer 2) while deduplicating open `(event_type, source_device)` alerts across ticks (`RuleDetectionEngine.run_detection_pipeline`):

![Dual-Layer Threat Detection Pipeline](../diagrams/06_threat_detection_pipeline.svg)

### Layer 1 Heuristics (`backend/app/detection/rule_engine.py`)
| Rule ID | Event Type | Default Threshold | Confidence (Pipeline / Sim) |
| :--- | :--- | :--- | :---: |
| `RULE-01` | `UNKNOWN_DEVICE` | Unregistered IP (`is_registered == False`) | `0.95` |
| `RULE-02` | `PORT_SCAN` | `>= 15` distinct destination ports in 60s | `0.92` (`0.94` sim) |
| `RULE-03` | `TRAFFIC_ANOMALY` | `>= 3.0x` baseline or `>= 500,000` bytes burst | `0.88` (`0.89` sim) |
| `RULE-04` | `SUSPICIOUS_OUTBOUND` | High-risk remote port (`4444`, `6667`, `1337`, `31337`, `21`, `23`) | `0.90` |
| `RULE-05` | `CRITICAL_ASSET_ACCESS` | Non-App-Server host connecting to `Database` (`192.168.1.21:5432`) | `0.96` |
| `RULE-06` | `FAILED_AUTH` | `>= 5` failed connections in 30s | `0.91` |
| `RULE-07` | `COMPROMISED_HOST` | Composite simulation / compromise scenario | `0.96` |

## 8.2 Role-Based Isolation Forest Pipeline & Explainability
To prevent heterogeneous hardware from triggering false positives, Layer 2 routes each 8-feature vector into its matching role ensemble (`endpoint`, `server`, `iot`, `network`, `global` with `contamination=0.02`, `random_state=42`):

![AI Anomaly Detection Pipeline](../diagrams/05_ai_pipeline.svg)

### Standardized Feature Vector (`feature_extractor.py`)
$$\mathbf{x} = [\text{packet\_count}, \text{bytes}, \text{connection\_count}, \text{connection\_duration}, \text{unique\_destination\_ports}, \text{unique\_destination\_ips}, \text{failed\_connections}, \text{traffic\_rate}]$$

### Calibration & Plain-Language XAI (`model.py`, `explainer.py`)
- Outliers (`decision_function < 0` or dimensional boundary violation) calibrate linearly into $[0.60, 0.95]$; inliers calibrate into $[0.08, 0.45]$.
- Flows scoring $\ge 0.58$ flag `ANOMALOUS` (`High >= 0.75`, `Medium >= 0.55`, `Low < 0.55`).
- Multipliers compare observed features directly against `ROLE_BASELINES` (e.g., *Traffic volume is 9.2× above baseline*), accompanied by an explicit advisory notice clarifying that **an anomaly is a statistical deviation, not definitive proof of an attack**.
