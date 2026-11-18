# NetGuardian REST API Reference

**OpenAPI Version:** `3.1.0` | **API Version:** `1.0.0`

Generated directly from the FastAPI application OpenAPI specification (`app.openapi()`).
Interactive documentation is available locally at `/docs` (Swagger UI) and `/redoc` (ReDoc) while the backend is running.

## Authentication, RBAC & CSRF Rules

- **Authentication:** Dual support for `Authorization: Bearer <JWT>` header (API clients) and `ng_session` (`HttpOnly`, `SameSite=Strict`) browser session cookie.
- **RBAC Roles:**
  - `ADMIN`: Full administrative control (user provisioning, device enrollment/deletion, mode/collector control, system settings, full reset).
  - `ANALYST`: Operational triage & simulation control (manage alerts, run detection/What-If/simulation, isolate/restore devices, export analytics/reports).
  - `Public`: Non-sensitive read telemetry, health checks, and `/api/auth/login`.
- **CSRF Protection:** All cookie-authenticated state-changing requests (`POST`, `PUT`, `PATCH`, `DELETE`) MUST include header `X-CSRF-Token` matching the `ng_csrf` cookie (double-submit pattern). Explicit `Authorization: Bearer` API requests bypass cookie CSRF.
- **Standard Error Schema:** Error responses return `{"detail": "<message>", "status_code": <code>}`.

## Endpoint Summary Matrix

| Method | Endpoint | Summary | Role Required | CSRF Requirement | Status Codes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GET` | `/` | Root | Public (no auth required) | Not required (safe/read-only or public) | `200` |
| `GET` | `/api/alerts` | Get Alerts | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/alerts/events` | Get Security Events | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `POST` | `/api/alerts/read-all` | Mark All Notifications Read | Authenticated (any active role) | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404` |
| `GET` | `/api/alerts/read-state` | Get User Read Notifications | Authenticated (any active role) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `POST` | `/api/alerts/read-state` | Mark Notification Read | Authenticated (any active role) | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/alerts/summary` | Get Alerts Summary | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `GET` | `/api/alerts/threats/events` | Get Security Events | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/alerts/{alert_id}` | Get Alert | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `PATCH` | `/api/alerts/{alert_id}` | Update Alert Status | Authenticated (any active role) | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/analytics` | Get Analytics Data | ANALYST or ADMIN | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `POST` | `/api/auth/login` | Login | Public (no auth required) | Issues `ng_session` (HttpOnly) + `ng_csrf` cookie & body `csrf_token` | `200`, `400`, `401`, `403`, `404`, `422` |
| `POST` | `/api/auth/logout` | Logout | Authenticated (any active role) | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404` |
| `GET` | `/api/auth/me` | Get Current Profile | Authenticated (any active role) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `GET` | `/api/auth/users` | List Users | ADMIN only | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `POST` | `/api/auth/users` | Create User | ADMIN only | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `POST` | `/api/collector/inject-packet` | Inject Fake Packet | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `POST` | `/api/collector/live-toggle` | Toggle Live Mode | ADMIN only | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/collector/status` | Get Collector Status | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `GET` | `/api/dashboard` | Get Dashboard Summary | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `GET` | `/api/devices` | Get Devices | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `POST` | `/api/devices` | Create Device | ADMIN only | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `DELETE` | `/api/devices/{device_id}` | Delete Device | ADMIN only | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/devices/{device_id}` | Get Device | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `PATCH` | `/api/devices/{device_id}` | Update Device | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/devices/{device_id}/risk-breakdown` | Get Device Risk Breakdown | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `POST` | `/api/digital-twin/sync` | Trigger Digital Twin Sync | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404` |
| `GET` | `/api/digital-twin/topology` | Get Digital Twin Topology | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `GET` | `/api/reports/export-html` | Export Report Html | ANALYST or ADMIN | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/reports/export-pdf` | Export Report Pdf | ANALYST or ADMIN | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/reports/summary` | Get Security Report Summary | ANALYST or ADMIN | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/settings` | Get All Settings | ANALYST or ADMIN | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `PATCH` | `/api/settings` | Update Settings | ADMIN only | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/settings/ai-model-info` | Get Ai Model Metadata | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `GET` | `/api/settings/audit-logs` | Get Audit Logs | ANALYST or ADMIN | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/settings/status` | Get System Status | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `POST` | `/api/simulation/demo/reset` | Reset Demo Scenario | ADMIN only | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404` |
| `POST` | `/api/simulation/demo/step` | Execute Demo Step | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/simulation/history` | List Simulation Runs | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `POST` | `/api/simulation/isolate` | Execute Simulated Isolation | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `POST` | `/api/simulation/restore/{device_id}` | Restore Isolated Device | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/simulation/runs` | List Simulation Runs | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `GET` | `/api/simulation/traffic/control` | Get Simulation Traffic Control | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `POST` | `/api/simulation/traffic/pause` | Pause Simulation Traffic | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404` |
| `POST` | `/api/simulation/traffic/resume` | Resume Simulation Traffic | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404` |
| `POST` | `/api/simulation/traffic/step` | Step Simulation Traffic | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `POST` | `/api/simulation/trigger-event` | Trigger Security Event | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `POST` | `/api/simulation/what-if` | Run What If Simulation | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/traffic` | Get Traffic Records | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/traffic/baseline` | Get Traffic Baseline | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `POST` | `/api/traffic/baseline/learn` | Learn Traffic Baseline | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `GET` | `/api/traffic/control` | Get Traffic Control | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `POST` | `/api/traffic/pause` | Pause Traffic | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404` |
| `POST` | `/api/traffic/pulse` | Trigger Traffic Pulse | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |
| `POST` | `/api/traffic/resume` | Resume Traffic | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404` |
| `GET` | `/api/traffic/stats` | Get Traffic Stats | Public (no auth required) | Not required (safe/read-only or public) | `200`, `400`, `401`, `403`, `404` |
| `POST` | `/api/traffic/step` | Step Traffic | ANALYST or ADMIN | Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt | `200`, `400`, `401`, `403`, `404`, `422` |

**Total Documented Endpoints:** `57`

---

## Detailed Endpoints by Functional Group

### Analytics

#### `GET /api/analytics` — Get Analytics Data

Returns rich aggregated network and security telemetry formatted for analytical charts.
All aggregations are computed entirely on the server using SQL (no raw dumps to browser).
Requires Admin or Analyst authentication.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `time_range` (query, optional), `range_minutes` (query, optional), `data_source` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

### Authentication

#### `POST /api/auth/login` — Login

Authenticate user, enforce rate limiting (keyed on username + IP),
set HttpOnly SameSite=Strict session cookie + CSRF token,
and automatically rehash legacy passwords to >= 600,000 iterations.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Issues `ng_session` (HttpOnly) + `ng_csrf` cookie & body `csrf_token`
- **Request Body:** `application/json` (`LoginRequest`)
- **Responses:** `200`: Successful Response [`Token`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `POST /api/auth/logout` — Logout

Log out authenticated user, clear HttpOnly & CSRF cookies, and record audit log.

- **Required Role:** Authenticated (any active role)
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `GET /api/auth/me` — Get Current Profile

Return authenticated user profile.

- **Required Role:** Authenticated (any active role)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response [`UserResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `GET /api/auth/users` — List Users

Admin-only endpoint: list all system users. Enforces 403 for non-admin.

- **Required Role:** ADMIN only
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `POST /api/auth/users` — Create User

Admin-only endpoint: register a new user account with 600,000-iteration PBKDF2 hash.

- **Required Role:** ADMIN only
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Request Body:** `application/json` (`UserCreate`)
- **Responses:** `200`: Successful Response [`UserResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

### Dashboard

#### `GET /api/dashboard` — Get Dashboard Summary

Returns all real-time cybersecurity KPI metrics, health score, open threats,
latest AI results, and comprehensive 'What should I do next?' guidance.
All data is derived from actual stored/simulated tables (never random).

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

### Devices

#### `GET /api/devices` — Get Devices

Retrieve all monitored/simulated network devices with optional filtering.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `search` (query, optional), `status` (query, optional), `criticality` (query, optional), `device_type` (query, optional), `device_source` (query, optional), `is_registered` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `POST /api/devices` — Create Device

Task 3: Add a new simulated device to the network inventory (Admin Only).
Validates IP format, MAC format, duplicate name, IP, and MAC.
Attaches the device to Core-Switch-01 and synchronizes with Digital Twin.

- **Required Role:** ADMIN only
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Request Body:** `application/json` (`DeviceCreate`)
- **Responses:** `200`: Successful Response [`DeviceResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `DELETE /api/devices/{device_id}` — Delete Device

Remove a device and its connections from the network. Requires Admin role.

- **Required Role:** ADMIN only
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Parameters:** `device_id` (path, required)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/devices/{device_id}` — Get Device

Retrieve details of a specific device.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `device_id` (path, required)
- **Responses:** `200`: Successful Response [`DeviceResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `PATCH /api/devices/{device_id}` — Update Device

Update device properties (criticality, status, trust score, isolation). Requires Analyst or Admin role.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Parameters:** `device_id` (path, required)
- **Request Body:** `application/json` (`DeviceUpdate`)
- **Responses:** `200`: Successful Response [`DeviceResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/devices/{device_id}/risk-breakdown` — Get Device Risk Breakdown

Retrieve mathematical risk breakdown and explanatory factors for a device.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `device_id` (path, required)
- **Responses:** `200`: Successful Response [`RiskBreakdownResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

### Digital Twin

#### `POST /api/digital-twin/sync` — Trigger Digital Twin Sync

Trigger explicit re-synchronization of Digital Twin with database (Task 3 & 6).

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `GET /api/digital-twin/topology` — Get Digital Twin Topology

Retrieve full in-memory Digital Twin network graph state.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

### Live Packet Collector

#### `POST /api/collector/inject-packet` — Inject Fake Packet

Test packet collector using injected packet headers (Task 3).
Proves parsing, flow aggregation, device auto-discovery (OBSERVED/unregistered),
and strictly verifies that NO payload or credential contents are stored in DB.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Request Body:** `application/json` (`PacketInjectionRequest`)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `POST /api/collector/live-toggle` — Toggle Live Mode

Toggle Live Monitoring Mode (Admin Only).
Requires explicit consent notice acknowledgement.
If capture driver or raw socket permissions are absent, automatically falls back to Simulation Mode.

- **Required Role:** ADMIN only
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Request Body:** `application/json` (`LiveToggleRequest`)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/collector/status` — Get Collector Status

Retrieve operational status, driver capability, and mode of packet collector.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

### Reports

#### `GET /api/reports/export-html` — Export Report Html

Generate professional printable HTML audit report.
Audit logged on generation. Requires Analyst or Admin role.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `time_range` (query, optional), `range_minutes` (query, optional), `data_source` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/reports/export-pdf` — Export Report Pdf

Generate professional multi-page downloadable PDF security report.
Audit logged on generation. Requires Analyst or Admin role.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `time_range` (query, optional), `range_minutes` (query, optional), `data_source` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/reports/summary` — Get Security Report Summary

Generate comprehensive structured NetGuardian Security Report object.
Audit logged on generation. Requires Analyst or Admin role.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `time_range` (query, optional), `range_minutes` (query, optional), `data_source` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

### Settings & System Status

#### `GET /api/settings` — Get All Settings

Retrieve all configurable system settings.
Accessible to Analysts (for read-only inspection) and Admins.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `PATCH /api/settings` — Update Settings

Update system operational settings and thresholds (Admin Only).
All inputs are strictly validated, saved to the database, and audit-logged.

- **Required Role:** ADMIN only
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Request Body:** `application/json` (`SettingsUpdate`)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/settings/ai-model-info` — Get Ai Model Metadata

Retrieve machine learning model metadata, training samples, and version.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `GET /api/settings/audit-logs` — Get Audit Logs

Retrieve system audit logs for administrative inspection.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `limit` (query, optional), `action` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/settings/status` — Get System Status

Retrieve operational health of all NetGuardian subsystem components from real live probes.
Provides detailed status and reasons when any component is degraded or unavailable.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response [`SystemStatusResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

### Simulation & What-If Studio

#### `POST /api/simulation/demo/reset` — Reset Demo Scenario

Reset the demonstration network, traffic, alerts, and topology back to baseline.
Requires Administrator privileges (Analyst receives 403 Forbidden).

- **Required Role:** ADMIN only
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `POST /api/simulation/demo/step` — Execute Demo Step

Execute or navigate to a specific step in the 12-step guided demo scenario.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Request Body:** `application/json` (`ScenarioStepRequest`)
- **Responses:** `200`: Successful Response [`ScenarioStepResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/simulation/history` — List Simulation Runs

Retrieve history of What-If simulation runs and attack path findings.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `POST /api/simulation/isolate` — Execute Simulated Isolation

Execute simulated isolation of a target device in the Digital Twin graph.
Demonstrates path severance without impacting physical network operations.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Request Body:** `application/json` (`IsolationRequest`)
- **Responses:** `200`: Successful Response [`IsolationResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `POST /api/simulation/restore/{device_id}` — Restore Isolated Device

Restore an isolated device back to online operational state.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Parameters:** `device_id` (path, required)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/simulation/runs` — List Simulation Runs

Retrieve history of What-If simulation runs and attack path findings.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `GET /api/simulation/traffic/control` — Get Simulation Traffic Control

Retrieve current simulation traffic control state (pause/running).

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `POST /api/simulation/traffic/pause` — Pause Simulation Traffic

Pause synthetic traffic generation.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `POST /api/simulation/traffic/resume` — Resume Simulation Traffic

Resume synthetic traffic generation.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `POST /api/simulation/traffic/step` — Step Simulation Traffic

Execute single simulation step (tick) even when paused.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Parameters:** `count` (query, optional), `scenario` (query, optional), `seed` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `POST /api/simulation/trigger-event` — Trigger Security Event

Task 2: Trigger one of 6 simulated security events.
Strictly accepts a JSON body payload only (query parameters not accepted).
1 UNKNOWN_DEVICE, 2 PORT_SCAN, 3 TRAFFIC_ANOMALY, 4 FAILED_AUTH, 5 SUSPICIOUS_OUTBOUND, 6 COMPROMISED_HOST.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Request Body:** `application/json` (`TriggerEventRequest`)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `POST /api/simulation/what-if` — Run What If Simulation

Execute graph-based What-If attack-path simulation.
Answers: 'What could happen if this device becomes compromised?'
Evaluates reachability, critical node proximity, and simulated path risk.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Request Body:** `application/json` (`WhatIfRequest`)
- **Responses:** `200`: Successful Response [`WhatIfResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

### System Status

#### `GET /` — Root

Return service banner, version metadata, active operating mode, and OpenAPI documentation URLs.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response [`RootStatusResponse`]

### Threats & Alerts

#### `GET /api/alerts` — Get Alerts

Retrieve security alerts with filtering by severity, status, event_type, date, and search.
Supports pagination and returns total counts in headers or paged wrapper.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `severity` (query, optional), `status` (query, optional), `event_type` (query, optional), `search` (query, optional), `date_from` (query, optional), `date_to` (query, optional), `skip` (query, optional), `limit` (query, optional), `paged` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/alerts/events` — Get Security Events

Retrieve underlying raw security events detected by Rule and AI engines.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `status` (query, optional), `event_type` (query, optional), `limit` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `POST /api/alerts/read-all` — Mark All Notifications Read

Mark all current alerts as read on the server for the authenticated user (Task 6).

- **Required Role:** Authenticated (any active role)
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `GET /api/alerts/read-state` — Get User Read Notifications

Retrieve list of alert IDs marked as read by the authenticated user on the server (Task 6).

- **Required Role:** Authenticated (any active role)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `POST /api/alerts/read-state` — Mark Notification Read

Mark specific alert(s) as read on the server for the authenticated user (Task 6).

- **Required Role:** Authenticated (any active role)
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Request Body:** `application/json` (`MarkReadRequest`)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/alerts/summary` — Get Alerts Summary

Retrieve counts and unread breakdown of security alerts.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `GET /api/alerts/threats/events` — Get Security Events

Retrieve underlying raw security events detected by Rule and AI engines.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `status` (query, optional), `event_type` (query, optional), `limit` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/alerts/{alert_id}` — Get Alert

Retrieve complete detail and explanation for a specific alert.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `alert_id` (path, required)
- **Responses:** `200`: Successful Response [`AlertResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `PATCH /api/alerts/{alert_id}` — Update Alert Status

Update lifecycle status of an alert (NEW, INVESTIGATING, CONTAINED, RESOLVED, FALSE_POSITIVE).
Requires authentication (Analyst or Admin). Unauthenticated requests receive 401.
All status transitions are persisted and recorded in the audit log.

- **Required Role:** Authenticated (any active role)
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Parameters:** `alert_id` (path, required)
- **Request Body:** `application/json` (`AlertUpdate`)
- **Responses:** `200`: Successful Response [`AlertResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

### Traffic Monitoring

#### `GET /api/traffic` — Get Traffic Records

Retrieve recent traffic stream records.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Parameters:** `limit` (query, optional), `anomalies_only` (query, optional), `data_source` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/traffic/baseline` — Get Traffic Baseline

Retrieve learned baseline traffic profiles per device.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `POST /api/traffic/baseline/learn` — Learn Traffic Baseline

Execute warm-up ticks of normal traffic to compute per-device baselines (bytes, connections, peers).

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Parameters:** `warm_up_ticks` (query, optional), `seed` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `GET /api/traffic/control` — Get Traffic Control

Retrieve current simulation traffic control state (pause/running).

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `POST /api/traffic/pause` — Pause Traffic

Pause synthetic traffic generation.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `POST /api/traffic/pulse` — Trigger Traffic Pulse

Generate a batch of synthetic traffic flows across active network nodes with seed and scenario options.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Parameters:** `count` (query, optional), `scenario` (query, optional), `seed` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

#### `POST /api/traffic/resume` — Resume Traffic

Resume synthetic traffic generation.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `GET /api/traffic/stats` — Get Traffic Stats

Aggregate traffic volume, packet totals, and protocol distribution.

- **Required Role:** Public (no auth required)
- **CSRF Rule:** Not required (safe/read-only or public)
- **Responses:** `200`: Successful Response [`TrafficStatsResponse`] ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`]

#### `POST /api/traffic/step` — Step Traffic

Execute exactly one simulation step (tick) even when paused.

- **Required Role:** ANALYST or ADMIN
- **CSRF Rule:** Required for Cookie auth (`X-CSRF-Token` matching `ng_csrf`); Bearer header exempt
- **Parameters:** `count` (query, optional), `scenario` (query, optional), `seed` (query, optional)
- **Responses:** `200`: Successful Response ; `400`: Bad request / validation rule violation [`ErrorResponse`] ; `401`: Missing or invalid JWT / session credentials [`ErrorResponse`] ; `403`: Insufficient role permissions (RBAC) or failed CSRF validation [`ErrorResponse`] ; `404`: Requested resource not found [`ErrorResponse`] ; `422`: Validation Error [`HTTPValidationError`]

---

## OpenAPI Data Schemas

| Schema Name | Fields |
| :--- | :--- |
| `AlertListResponse` | `items`, `total`, `skip`, `limit` |
| `AlertResponse` | `id`, `event_id`, `event_type`, `title`, `severity`, `message`, `source_ip`, `destination_ip`, `rule_name`, `detection_method`, … (+9 more) |
| `AlertUpdate` | `status` |
| `AttackPathSchema` | `source_node`, `destination_node`, `path`, `hop_count`, `risk`, `simulated_risk_level`, `target_criticality`, `target_criticality_val`, `hop_factor`, `average_trust`, … (+3 more) |
| `ComponentStatus` | `name`, `status`, `ok`, `reason` |
| `DeviceCreate` | `device_name`, `ip_address`, `mac_address`, `device_type`, `os_type`, `criticality`, `trust_level`, `status`, `trust_score` |
| `DeviceResponse` | `id`, `device_name`, `ip_address`, `mac_address`, `device_type`, `os_type`, `status`, `criticality`, `trust_level`, `risk_score`, … (+6 more) |
| `DeviceUpdate` | `device_name`, `criticality`, `trust_level`, `status`, `trust_score`, `is_isolated` |
| `ErrorResponse` | `detail`, `status_code` |
| `HTTPValidationError` | `detail` |
| `IsolationRequest` | `target_device_id`, `reason` |
| `IsolationResponse` | `target_device_id`, `device_name`, `ip_address`, `is_isolated`, `status`, `edges_severed`, `reachability_before`, `reachability_after`, `simulated_risk_before`, `simulated_risk_after`, … (+4 more) |
| `LiveToggleRequest` | `enabled`, `consent_granted` |
| `LoginRequest` | `username`, `password` |
| `MarkReadRequest` | `alert_id`, `alert_ids` |
| `PacketInjectionRequest` | `source_ip`, `destination_ip`, `protocol`, `source_port`, `destination_port`, `packet_count`, `bytes`, `payload` |
| `RiskBreakdownResponse` | `device_id`, `device_name`, `risk_score`, `trust_score`, `status`, `factors`, `formula` |
| `RiskFactor` | `name`, `impact`, `description` |
| `RootStatusResponse` | `project`, `tagline`, `version`, `status`, `system_mode`, `docs_url`, `redoc_url` |
| `ScenarioStepRequest` | `step_number` |
| `ScenarioStepResponse` | `step_number`, `title`, `description`, `narration`, `target_page`, `action`, `affected_device`, `event_generated`, `alert_created`, `digital_twin_state`, … (+1 more) |
| `SecurityEventResponse` | `id`, `event_type`, `severity`, `source_device`, `destination_device`, `description`, `confidence`, `status`, `detection_method`, `occurrence_count`, … (+2 more) |
| `SettingsUpdate` | `traffic_anomaly_threshold`, `port_scan_threshold`, `failed_auth_threshold`, `unknown_device_detection`, `simulation_tick_seconds`, `traffic_generation_rate`, `simulated_devices_count`, `simulation_seed`, `session_timeout_minutes`, `password_min_length`, … (+2 more) |
| `SystemStatusResponse` | `backend`, `database`, `ai_engine`, `digital_twin`, `network_collector`, `system_mode`, `active_devices`, `active_threats`, `total_packets_processed`, `simulated_ticks`, … (+1 more) |
| `Token` | `access_token`, `token_type`, `role`, `username`, `csrf_token` |
| `TrafficRecordResponse` | `id`, `timestamp`, `source_ip`, `destination_ip`, `protocol`, `source_port`, `destination_port`, `packet_count`, `bytes`, `duration`, … (+2 more) |
| `TrafficStatsResponse` | `total_packets`, `total_bytes`, `active_connections`, `anomalous_records`, `protocol_distribution` |
| `TriggerEventRequest` | `event_type`, `source_ip`, `target_ip` |
| `UserCreate` | `username`, `email`, `password`, `role` |
| `UserResponse` | `id`, `username`, `email`, `role`, `created_at`, `last_login` |
| `ValidationError` | `loc`, `msg`, `type`, `input`, `ctx` |
| `WhatIfRequest` | `target_device_id`, `scenario` |
| `WhatIfResponse` | `simulation_id`, `target_device`, `source_device`, `target_ip`, `scenario`, `scenario_text`, `potential_reach_path`, `path_display`, `reachable_systems`, `reachable_nodes`, … (+20 more) |
