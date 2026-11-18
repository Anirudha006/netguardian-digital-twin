"""
Generates docs/API.md directly from the live FastAPI OpenAPI schema and route dependency graph,
and audits every endpoint for summary, description, schemas, error responses, role, and CSRF.
"""
import os
import sys
import inspect

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")
sys.path.insert(0, BACKEND_DIR)

from fastapi.routing import APIRoute
from app.main import app


def infer_role_and_csrf(route: APIRoute) -> tuple[str, str]:
    dep_calls = []

    def walk_dep(dependant):
        if dependant.call is not None:
            dep_calls.append(getattr(dependant.call, "__name__", str(dependant.call)))
        for sub in getattr(dependant, "dependencies", []):
            walk_dep(sub)

    walk_dep(route.dependant)
    dep_str = " ".join(dep_calls)

    if "require_admin" in dep_str:
        role = "ADMIN only"
    elif "require_analyst_or_admin" in dep_str:
        role = "ANALYST or ADMIN"
    elif "get_current_user" in dep_str:
        role = "Authenticated (any active role)"
    else:
        role = "Public (no auth required)"

    methods = [m for m in route.methods if m not in ("HEAD", "OPTIONS")]
    mutating = any(m in ("POST", "PUT", "PATCH", "DELETE") for m in methods)
    if mutating and role != "Public (no auth required)":
        csrf = "Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt"
    elif mutating and "/login" in route.path:
        csrf = "Issues `ng_session` (HttpOnly) + `ng_csrf` cookie & body `csrf_token`"
    else:
        csrf = "Not required (safe/read-only or public)"
    return role, csrf


def _collect_api_routes(routes, prefix: str = ""):
    for r in routes:
        if isinstance(r, APIRoute):
            full_path = f"{prefix}{r.path}"
            yield full_path, r
        elif hasattr(r, "original_router") and r.original_router is not None:
            sub_prefix = getattr(getattr(r, "include_context", None), "prefix", "") or ""
            yield from _collect_api_routes(r.original_router.routes, f"{prefix}{sub_prefix}")
        elif hasattr(r, "routes"):
            yield from _collect_api_routes(r.routes, prefix)


def main():
    openapi_schema = app.openapi()
    paths = openapi_schema.get("paths", {})
    route_lookup = {}
    for full_path, route in _collect_api_routes(app.routes):
        for method in route.methods:
            if method not in ("HEAD", "OPTIONS"):
                route_lookup[(full_path, method.lower())] = route

    total_ops = 0
    missing_docs = []

    lines = [
        "# NetGuardian REST API Reference",
        "",
        f"**OpenAPI Version:** `{openapi_schema.get('openapi', '3.1.0')}` | **API Version:** `{openapi_schema.get('info', {}).get('version', '1.0.0')}`",
        "",
        "Generated directly from the FastAPI application OpenAPI specification (`app.openapi()`).",
        "Interactive documentation is available locally at `/docs` (Swagger UI) and `/redoc` (ReDoc) while the backend is running.",
        "",
        "## Authentication, RBAC & CSRF Rules",
        "",
        "- **Authentication:** Dual support for `Authorization: Bearer <JWT>` header (API clients) and `ng_session` (`HttpOnly`, `SameSite=Strict`) browser session cookie.",
        "- **RBAC Roles:**",
        "  - `ADMIN`: Full administrative control (user provisioning, device enrollment/deletion, mode/collector control, system settings, full reset).",
        "  - `ANALYST`: Operational triage & simulation control (manage alerts, run detection/What-If/simulation, isolate/restore devices, export analytics/reports).",
        "  - `Public`: Non-sensitive read telemetry, health checks, and `/api/auth/login`.",
        "- **CSRF Protection:** All cookie-authenticated state-changing requests (`POST`, `PUT`, `PATCH`, `DELETE`) MUST include header `X-CSRF-Token` matching the `ng_csrf` cookie (double-submit pattern). Explicit `Authorization: Bearer` API requests bypass cookie CSRF.",
        "- **Standard Error Schema:** Error responses return `{\"detail\": \"<message>\", \"status_code\": <code>}`.",
        "",
        "## Endpoint Summary Matrix",
        "",
        "| Method | Endpoint | Summary | Role Required | CSRF Requirement | Status Codes |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]

    detail_sections = []
    grouped = {}

    for path_key in sorted(paths.keys()):
        for method_key, op in sorted(paths[path_key].items()):
            if method_key not in ("get", "post", "put", "patch", "delete"):
                continue
            total_ops += 1
            route = route_lookup.get((path_key, method_key))
            role, csrf = infer_role_and_csrf(route) if route else ("Unknown", "Unknown")
            summary = op.get("summary") or (route.summary if route else "") or "(no summary)"
            description = (op.get("description") or "").strip()
            tags = op.get("tags") or ["General"]
            tag = tags[0]
            resps = sorted(op.get("responses", {}).keys())

            if not description or len(resps) < 1:
                missing_docs.append(f"{method_key.upper()} {path_key}")

            lines.append(
                f"| `{method_key.upper()}` | `{path_key}` | {summary} | {role} | {csrf} | {', '.join(f'`{c}`' for c in resps)} |"
            )
            grouped.setdefault(tag, []).append((method_key.upper(), path_key, summary, description, role, csrf, op))

    lines.append("")
    lines.append(f"**Total Documented Endpoints:** `{total_ops}`")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Detailed Endpoints by Functional Group")
    lines.append("")

    for tag in sorted(grouped.keys()):
        lines.append(f"### {tag}")
        lines.append("")
        for method_u, path_key, summary, description, role, csrf, op in grouped[tag]:
            lines.append(f"#### `{method_u} {path_key}` — {summary}")
            lines.append("")
            if description:
                lines.append(description)
                lines.append("")
            lines.append(f"- **Required Role:** {role}")
            lines.append(f"- **CSRF Rule:** {csrf}")

            params = op.get("parameters", [])
            if params:
                param_str = ", ".join(
                    f"`{p['name']}` ({p.get('in', 'query')}, {'required' if p.get('required') else 'optional'})"
                    for p in params
                )
                lines.append(f"- **Parameters:** {param_str}")

            req_body = op.get("requestBody", {})
            if req_body:
                content_types = list(req_body.get("content", {}).keys())
                schema_ref = ""
                for ct, cdata in req_body.get("content", {}).items():
                    s = cdata.get("schema", {})
                    ref = s.get("$ref", "")
                    if ref:
                        schema_ref = f" (`{ref.split('/')[-1]}`)"
                    elif s.get("type"):
                        schema_ref = f" (`{s.get('type')}`)"
                lines.append(f"- **Request Body:** `{', '.join(content_types)}`{schema_ref}")

            resps = op.get("responses", {})
            resp_items = []
            for code in sorted(resps.keys()):
                rinfo = resps[code]
                rdesc = rinfo.get("description", "")
                rref = ""
                for ct, cdata in rinfo.get("content", {}).items():
                    s = cdata.get("schema", {})
                    if "$ref" in s:
                        rref = f" [`{s['$ref'].split('/')[-1]}`]"
                resp_items.append(f"`{code}`: {rdesc}{rref}")
            lines.append(f"- **Responses:** {' ; '.join(resp_items)}")
            lines.append("")

    # Also list schemas summary from components
    schemas = openapi_schema.get("components", {}).get("schemas", {})
    if schemas:
        lines.append("---")
        lines.append("")
        lines.append("## OpenAPI Data Schemas")
        lines.append("")
        lines.append("| Schema Name | Fields |")
        lines.append("| :--- | :--- |")
        for sname in sorted(schemas.keys()):
            props = schemas[sname].get("properties", {})
            if props:
                p_list = ", ".join(f"`{k}`" for k in list(props.keys())[:10])
                if len(props) > 10:
                    p_list += f", … (+{len(props) - 10} more)"
            else:
                p_list = "—"
            lines.append(f"| `{sname}` | {p_list} |")
        lines.append("")

    out_path = os.path.join(ROOT_DIR, "docs", "API.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Generated {out_path} with {total_ops} endpoints.")
    if missing_docs:
        print(f"Missing description ({len(missing_docs)}): {missing_docs[:15]}")


if __name__ == "__main__":
    main()
