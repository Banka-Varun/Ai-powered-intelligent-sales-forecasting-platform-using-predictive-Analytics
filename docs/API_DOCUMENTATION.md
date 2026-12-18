# SalesGenie AI - API Documentation

Version: 1.1.0
OpenAPI: 3.1.0
Base URL: http://127.0.0.1:8000

## 1. Overview

SalesGenie AI exposes APIs for lead management, intelligence, outreach, scoring, CRM, conversation intelligence, analytics, authentication, access management, and Google authentication.

The generated OpenAPI schema contains 50 registered paths.

## 2. Interactive documentation

- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json
- Health: http://127.0.0.1:8000/health
## 3. Local Setup

Run from the project root:

- Activate: .\.venv\Scripts\Activate.ps1
- Migrate: alembic upgrade head
- Start: uvicorn app.main:app --reload

## 4. Authentication and Authorization

Most application endpoints require authentication.

Supported methods: Bearer token and HTTP-only salesgenie_session cookie.

Login: POST /api/auth/login
Browser login: POST /api/auth/login/browser
Current user: GET /api/auth/me
Logout: POST /api/auth/logout

### Roles

| Role | Access |
|---|---|
| sales | Sales operations, subject to ownership restrictions |
| admin | Administrative operations and restricted CRM actions |

### Token configuration

- Algorithm: HS256
- Expiry: 3600 seconds
- Issuer: salesgenie-local
- Audience: salesgenie-api
- Required variable: SALESGENIE_JWT_SECRET
- Minimum secret length: 32 characters

The server validates the token, session, and active user. Never commit credentials or signing secrets.
## 5. API Endpoint Reference

### 5.1 System

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Application health information |

### 5.2 Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/auth/login | Bearer-token login |
| POST | /api/auth/login/browser | Browser login |
| GET | /api/auth/me | Current user profile |
| POST | /api/auth/logout | End session |

### 5.3 Access Management (Admin only)

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/access/requests | List access requests |
| POST | /api/access/requests/{request_id}/approve | Approve request |
| POST | /api/access/requests/{request_id}/reject | Reject request |
| POST | /api/access/requests/{request_id}/revoke | Revoke request |

### 5.4 Google Authentication

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/auth/google/start | Start OAuth flow |
| GET | /api/auth/google/callback | OAuth callback |
| POST | /api/auth/google/exchange | Exchange authentication handoff |
| POST | /api/auth/google/exchange/browser | Browser exchange |
| POST | /api/auth/google/status | Check authentication status |
| POST | /api/auth/google/status/browser | Browser status check |

Google authentication requires valid OAuth configuration and uses state, nonce, PKCE, email verification, and administrator approval. Missing configuration can result in HTTP 503.
### 5.5 Lead Management

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/leads | List and filter leads |
| POST | /api/leads | Create a lead |
| GET | /api/leads/export | Export filtered leads as CSV |
| POST | /api/leads/import | Import leads from a file |
| GET | /api/leads/{lead_id} | Retrieve a lead |
| PATCH | /api/leads/{lead_id} | Update a lead |
| DELETE | /api/leads/{lead_id} | Delete a lead (admin only) |

#### List query parameters

| Parameter | Description | Default |
|---|---|---|
| search | Search term | None |
| lead_status | Filter by lead status | None |
| industry | Filter by industry | None |
| page | Page number (minimum 1) | 1 |
| page_size | Page size (1-100) | 20 |
| active_only | Return active leads only | false |

The paginated response contains total, page, page_size, and items.

#### Lead creation

POST /api/leads requires company_name. Optional fields include industry, contact_name, contact_email, phone, lead_status, company_size, engagement_score, estimated_deal_value_inr, notes, source, and is_active.

Supported lead statuses: New, Contacted, Qualified, Converted.

#### CSV export

GET /api/leads/export accepts search, lead_status, and industry filters. It returns a CSV attachment with a UTF-8 BOM and formula-injection protection. owner_id is excluded. Sales users export their own leads; administrators can export across owners.

#### Lead import

POST /api/leads/import accepts a multipart file and duplicate_policy query parameter.

Supported duplicate policies: reject, skip, update_existing.

The import report includes inserted, rejected, duplicate, updated, skipped, and row-level issue details.
### 5.6 Lead Intelligence

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/intelligence/{lead_id}/analyze | Generate lead intelligence |
| GET | /api/intelligence/{lead_id} | Retrieve lead intelligence |

Intelligence results include company summary, industry context, potential needs, opportunities, observations, information gaps, qualification score, qualification band, contributing factors, methodology, and creation timestamp.

### 5.7 AI Outreach

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/outreach/generate | Generate an outreach draft |
| GET | /api/outreach/leads/{lead_id}/drafts | List drafts for a lead |

Generation request fields:
- lead_id (required)
- tone: Professional, Friendly, Concise, or Persuasive
- communication_goal: Discovery call, Introduction, Follow-up, Meeting request, or Re-engagement
- email_length: Short, Medium, or Long

The response includes email subject, email content, tone, communication goal, provider, mock-mode indicator, campaign status, and creation timestamp. Generating a draft does not send an email.

### 5.8 Lead Scoring

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/scoring/model/status | Retrieve scoring model status |
| POST | /api/scoring/{lead_id}/score | Calculate a lead score |
| GET | /api/scoring/{lead_id} | Retrieve scoring result |

Scoring results can include score, priority band, contributing factors, conversion probability when available, prediction mode, model version, recommended action, recommendation reason, recommendation priority, supporting factors, and suggested outreach goal.

Model status reports availability, mode, version, metrics when available, and a notice. A heuristic prediction is not a guarantee of conversion.
### 5.9 CRM Integrations

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/crm/mappings/{provider} | Retrieve CRM field mappings |
| GET | /api/crm/preview/{provider}/{lead_id} | Preview a CRM operation |
| POST | /api/crm/sync/{provider}/{lead_id} | Synchronize a lead |
| POST | /api/crm/salesforce/pull | Pull Salesforce records |
| GET | /api/crm/logs/{lead_id} | Retrieve CRM synchronization logs |

Supported providers: salesforce and hubspot.

CRM synchronization supports dry_run and confirm_live. Dry-run is the default. Live synchronization requires explicit confirmation, valid integration configuration, and appropriate authorization.

Salesforce pull supports confirm_live and a record limit. The default limit is 200, with an allowed range of 1-1000.

Sensitive CRM operations and synchronization logs are administrator-restricted.

### 5.10 Conversation Intelligence and CRM Activities

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/conversations/summarize | Summarize a conversation transcript |
| GET | /api/interactions | List saved interactions |
| GET | /api/interactions/{interaction_id} | Retrieve an interaction |
| POST | /api/crm/activities/{lead_id} | Create a CRM activity |
| GET | /api/crm/activities/{lead_id} | List activities for a lead |
| POST | /api/crm/activities/{activity_id}/sync/{provider} | Synchronize an activity |

The summarization request accepts a transcript of 10-50,000 characters, optional lead and meeting metadata, and a save flag.

Summary results can include summary, key points, customer concerns, action items, next steps, processing engine, and saved status.

Activity kinds: call, meeting, task, note. An activity requires a subject; description and due date are optional.
### 5.11 CRM Deal Stages

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/crm/deal-stages | Retrieve deal-stage information |
| POST | /api/crm/deal-stages/{lead_id}/sync/{provider} | Synchronize deal-stage information |

Synchronization supports dry_run and explicit live confirmation. Administrator authorization is required.

### 5.12 HubSpot Live Sync

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/hubspot/connect | Start or configure a HubSpot connection |
| GET | /api/hubspot/oauth/callback | Handle HubSpot OAuth callback |
| POST | /api/hubspot/webhooks | Receive HubSpot webhook events |
| PUT | /api/hubspot/records/{kind}/{local_id} | Submit a local record change |
| GET | /api/hubspot/records/{kind} | List integration records |
| GET | /api/hubspot/status | Retrieve integration status |
| GET | /api/hubspot/jobs | List synchronization jobs |
| POST | /api/hubspot/jobs/{job_id}/retry | Retry a synchronization job |
| POST | /api/hubspot/reconcile | Request reconciliation |

IMPORTANT: In the current local authentication demo, the HubSpot router uses the local_hubspot_disabled dependency. It requires administrator authorization and then returns HTTP 503. Therefore, these registered routes are not operational locally, including the webhook endpoint.

HubSpot administrative endpoints also define the X-CRM-Admin-Key header. Keep this key private.
### 5.13 Analytics

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/analytics/summary | Retrieve lead and pipeline summary metrics |
| GET | /api/analytics/response-time | Retrieve response-time analytics |
| GET | /api/analytics/lead-details | Retrieve analytics for selected leads |

Query parameters:
- summary: active_only (boolean, default false).
- lead-details: lead_ids (required list of 1-100 lead IDs).

Analytics endpoints require authentication. Results are subject to the caller's data-access permissions.

## 6. API Conventions and Security

### 6.1 HTTP Status and Validation

- 200: Request completed successfully.
- 201: Resource created, where applicable.
- 204: Successful operation with no response body, where applicable.
- 401: Missing or invalid authentication.
- 403: Authenticated caller lacks required permission.
- 404: Requested resource was not found.
- 422: Request validation failed.
- 503: Required service or integration is unavailable.

Exact status codes depend on the endpoint and its implementation. Refer to Swagger for the registered operation details.

### 6.2 Validation

FastAPI validates request parameters and request bodies using the registered schemas. Invalid values or missing required fields can produce HTTP 422 responses. Check field constraints and enum values in Swagger before submitting requests.

### 6.3 Security Guidance

- Keep JWT signing secrets, CRM administrator keys, OAuth client secrets, and provider tokens out of source control.
- Use HTTPS outside local development.
- Do not share bearer tokens or session cookies.
- Use administrator privileges only for administrative operations.
- Keep CRM synchronization in dry-run mode until live execution is explicitly approved.
- Do not expose customer transcripts or CRM data in public logs.

### 6.4 Response Schema Notes

Some endpoints return dynamic JSON structures or integration-specific responses. Their OpenAPI response schemas may be less detailed than the runtime payload. The CSV export endpoint returns a downloadable CSV attachment; its OpenAPI response schema may not fully describe the file content.

## 7. Interactive API Reference

Use the running application for the authoritative, machine-generated API specification:
- Swagger UI: /docs
- OpenAPI JSON: /openapi.json
- Health check: /health

Swagger reflects routes registered by the running application. A registered route does not guarantee that an external integration is enabled or available in the current environment.
