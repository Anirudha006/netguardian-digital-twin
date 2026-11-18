# Chapter 7: Implementation Details & Security Hardening

## 7.1 Backend Engineering (`backend/app/`)
The FastAPI backend implements 57 documented REST operations organized across 11 route modules (`auth`, `dashboard`, `devices`, `traffic`, `alerts`, `digital_twin`, `simulation`, `analytics`, `reports`, `settings`, `collector`). Shared error schemas (`ErrorResponse`) and HTTP status contracts (`400`, `401`, `403`, `404`, `422`) are emitted automatically in OpenAPI 3.1 (`/docs`, `/redoc`, [`../API.md`](../API.md)).

### Key Implementation Safeguards
- **Cryptographic Identity:** Passwords are salted (`secrets.token_hex(16)`) and hashed using `PBKDF2-HMAC-SHA256` at `600,000` iterations (`auth_service.py`), compared via `secrets.compare_digest` with enforced password complexity rules and production refusal if default demo passwords remain configured (`ENVIRONMENT=production`).
- **Dual Session & CSRF Defense:** Supports `Authorization: Bearer <JWT>` for API automation alongside `HttpOnly`, `SameSite=Strict` browser cookies (`ng_session`) paired with a double-submit `X-CSRF-Token` matching `ng_csrf`.
- **Rate Limiting Resistant to Proxy Spoofing:** Login throttling ignores untrusted `X-Forwarded-For` headers unless originating from configured `TRUSTED_PROXIES`.
- **Browser Hardening Headers (`main.py`):** Every HTTP response injects `Content-Security-Policy` (`default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'`), `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Strict-Transport-Security`, and `Referrer-Policy`.
- **Append-Only Audit Trail:** Database startup creates SQLite `BEFORE UPDATE` and `BEFORE DELETE` triggers raising aborts against any retroactive modification to `audit_logs`.

## 7.2 Frontend Security Console (`frontend/src/`)
Built with React 18 and Vite using clean light-themed CSS (`#f8fafc` canvas, `#ffffff` cards, high-contrast WCAG-compliant slate ink), the UI spans Login, Dashboard, Network Inventory/Map/Traffic, Digital Twin, Threats & Alerts, What-If Simulation, Analytics (7 SQL-aggregated charts with `Show as table` toggles), Security Reports (11 sections + PDF export), Settings & Diagnostics, Profile, and the Help Center:
- Global `:focus-visible` keyboard focus rings (`2px solid #2563eb`).
- Reusable `<InfoTooltip />` inline popovers (*"What does this mean?"*) explaining `Risk Score`, `Trust Score`, `AI Anomaly Score`, `Digital Twin`, and `What-If Attack Simulation`.
- Single-column responsive stacking at `<= 900px` and verified zero horizontal overflow at `768px` tablet width.
