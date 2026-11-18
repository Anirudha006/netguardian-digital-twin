import os
import re
import inspect

from app.main import app
from app.services import health_calculator
from app.ml.feature_extractor import FEATURE_NAMES
from app.ml.explainer import ROLE_BASELINES
from app.ml.model import ai_detector
from app.digital_twin.twin_engine import DigitalTwinEngine
from app.config import settings

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
METHODOLOGY_PATH = os.path.join(ROOT_DIR, "docs", "METHODOLOGY.md")
API_DOC_PATH = os.path.join(ROOT_DIR, "docs", "API.md")


def test_methodology_matches_code_constants():
    """
    Phase 10 Task 4: Ensure docs/METHODOLOGY.md stays strictly synchronized with live
    scoring weights, multipliers, thresholds, baselines, and ML features in code.
    """
    assert os.path.exists(METHODOLOGY_PATH), "docs/METHODOLOGY.md is missing"
    with open(METHODOLOGY_PATH, "r", encoding="utf-8") as f:
        doc = f.read()

    # 1. Criticality multipliers in health_calculator.py
    for tier, mult in health_calculator.CRITICALITY_MULTIPLIERS.items():
        assert f"`{tier}` (${mult}\\times$)" in doc or f"{tier} (`{mult}`)" in doc or f"`{tier}` ({mult})" in doc or (
            tier in doc and str(mult) in doc
        ), f"CRITICALITY_MULTIPLIERS[{tier}]={mult} missing from docs/METHODOLOGY.md"
        assert re.search(rf"{tier}.*{re.escape(str(mult))}", doc), (
            f"Criticality multiplier {tier}={mult} not accurately documented"
        )

    # 2. Base Trust Map in health_calculator.py
    for tier, trust_val in health_calculator.BASE_TRUST_MAP.items():
        assert re.search(rf"{trust_val:.1f}.*{tier}", doc), (
            f"BASE_TRUST_MAP[{tier}]={trust_val} missing/mismatched in docs/METHODOLOGY.md"
        )

    # 3. Base Alert Impact points in health_calculator.py
    for ev_type, pts in health_calculator.BASE_ALERT_IMPACT.items():
        assert re.search(rf"`{ev_type}`\s*\(\${pts}\$\)", doc), (
            f"BASE_ALERT_IMPACT[{ev_type}]={pts} missing/mismatched in docs/METHODOLOGY.md"
        )

    # 4. Containment credit (-10.0) and state factors match calculate_device_risk_breakdown
    risk_src = inspect.getsource(health_calculator.calculate_device_risk_breakdown)
    assert '"impact": -10.0' in risk_src
    assert "-10.0" in doc and "containment credit" in doc.lower()
    assert "-20.0" not in doc, "Stale -20.0 containment credit reference found in docs/METHODOLOGY.md"
    assert '"impact": 10.0' in risk_src and "10.0" in doc
    assert '"impact": 20.0' in risk_src and "20.0" in doc

    # 5. Network Health thresholds and penalty weights
    health_src = inspect.getsource(health_calculator.calculate_network_health)
    for required_token in ["15.0", "10.0", "5.0", "2.0", "8.0", "2.5", "6.0", "3.0", "70.0", "85.0", "50.0"]:
        assert required_token in health_src
        assert required_token in doc, f"Health weight/threshold {required_token} missing from docs/METHODOLOGY.md"

    # 6. What-If simulated path risk weights (0.30, 0.35, 0.15, 0.20) & target criticalities
    twin_src = inspect.getsource(DigitalTwinEngine.simulate_what_if_compromise)
    for weight in ["0.30", "0.35", "0.15", "0.20"]:
        assert weight in twin_src
        assert weight in doc, f"Path risk weight {weight} missing from docs/METHODOLOGY.md"
    for crit_val in ["95.0", "70.0", "45.0", "20.0"]:
        assert crit_val in twin_src and crit_val in doc
    for band in ["80.0", "55.0", "30.0"]:
        assert band in twin_src and band in doc

    # 7. Default detection thresholds from config.py
    assert str(settings.PORT_SCAN_THRESHOLD) in doc
    assert str(settings.TRAFFIC_ANOMALY_THRESHOLD) in doc
    assert str(settings.FAILED_AUTH_THRESHOLD) in doc

    # 8. ML features, contamination, and ROLE_BASELINES
    for feat in FEATURE_NAMES:
        assert feat in doc, f"ML feature {feat} missing from docs/METHODOLOGY.md"
    assert str(ai_detector.contamination) in doc
    assert "0.58" in doc
    for feat_name, endpoint_val in ROLE_BASELINES["endpoint"].items():
        assert re.search(rf"`{feat_name}`\s*\|\s*`{endpoint_val}`", doc), (
            f"ROLE_BASELINES['endpoint']['{feat_name}']={endpoint_val} mismatch in docs/METHODOLOGY.md"
        )


def test_openapi_and_api_docs_complete():
    """
    Phase 10 Task 2: Verify OpenAPI schema completeness and docs/API.md coverage.
    """
    spec = app.openapi()
    paths = spec.get("paths", {})
    assert len(paths) >= 40, "Unexpectedly small API path surface"

    schemas = spec.get("components", {}).get("schemas", {})
    assert "ErrorResponse" in schemas, "OpenAPI components must expose ErrorResponse schema"

    assert os.path.exists(API_DOC_PATH), "docs/API.md does not exist"
    with open(API_DOC_PATH, "r", encoding="utf-8") as f:
        api_doc = f.read()

    for path_key, methods in paths.items():
        for method_key, op in methods.items():
            if method_key not in ("get", "post", "put", "patch", "delete"):
                continue
            assert (op.get("description") or op.get("summary")), f"Missing summary/description on {method_key.upper()} {path_key}"
            assert f"| `{method_key.upper()}` | `{path_key}` |" in api_doc, (
                f"Endpoint {method_key.upper()} {path_key} missing from docs/API.md"
            )
            if path_key != "/":
                resps = op.get("responses", {})
                assert "401" in resps and "403" in resps, f"Missing 401/403 OpenAPI responses on {method_key.upper()} {path_key}"
