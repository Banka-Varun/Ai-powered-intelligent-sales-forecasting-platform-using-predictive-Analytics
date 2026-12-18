# API Contracts Â· SalesGenie AI v1.1

Base URL: `http://127.0.0.1:8000`. Interactive OpenAPI: [`/docs`](http://127.0.0.1:8000/docs) (available after backend startup).

- JSON request/response by default; `POST /api/leads/import` consumes `multipart/form-data`.
- Pydantic request validation returns HTTP **422** and standard FastAPI `detail` entries.
- A missing lead/saved analysis/saved score returns **404**.
- Duplicate new or updated lead returns **409**.
- CSV upload format errors return **400**; excessive file size **413**.
- All times are ISO 8601 date strings; IDs are positive integer database keys.

## General resource

| Method | Endpoint | Body | Successful response | Errors |
|---|---|---|---|---|
| GET | `/health` | none | 200 `{"status":"ok","application":"SalesGenie AI","active_modules":5}` | â€“ |

## Module 1 Â· Leads

| Method | Endpoint | Body / query | Successful response | Errors |
|---|---|---|---|---|
| GET | `/api/leads` | `search?`, `lead_status?`, `industry?`, `page=1`, `page_size=20`, `active_only=false` | 200 `{total,page,page_size,items:[LeadRead]}` | 422 invalid page/status |
| POST | `/api/leads` | `LeadCreate` JSON | 201 `LeadRead` | 409 duplicate, 422 invalid |
| POST | `/api/leads/import` | multipart file `file` `.csv`, query `duplicate_policy=reject\|skip\|update_existing` | 200 `ImportReport` | 400 invalid file/header, 413 too large, 422 invalid policy |
| GET | `/api/leads/{lead_id}` | none | 200 `LeadRead` | 404 |
| PATCH | `/api/leads/{lead_id}` | `LeadUpdate` partial JSON | 200 `LeadRead` | 404, 409, 422 |
| DELETE | `/api/leads/{lead_id}` | none | 204 empty body | 404 |

**LeadCreate JSON example**:

```json
{
  "company_name": "Northstar Retail",
  "industry": "Retail",
  "contact_name": "Asha Menon",
  "email": "asha@northstar.example",
  "phone": "+91 9000000011",
  "lead_status": "Qualified",
  "company_size": "51-200",
  "engagement_score": 82,
  "notes": "Interested in exploring a discovery call",
  "source": "Webinar",
  "is_active": true
}
```

`company_name` required (1â€“200 characters), default `lead_status="New"`, `engagement_score=0`, `is_active=true`. Email is nullable but must validate if supplied. `industry`, `contact_name`, `phone`, `company_size`, `notes`, `source` are optional. `LeadRead` adds `lead_id`, `created_at`, `updated_at`. `LeadUpdate` allows any subset of editable fields but forbids null for required attributes. A standard 201 response resembles the request with these extra attributes.

**LeadPage** example: `{"total":1,"page":1,"page_size":20,"items":[{"lead_id":1,"company_name":"Northstar Retail", ...}]}`. Paginated results are ordered by newest creation time then ID.

**CSV report** example:

```json
{
  "inserted": 2,
  "rejected": 1,
  "duplicate": 1,
  "updated": 0,
  "skipped": 0,
  "issues": [{"row": 3, "reason_code": "DUPLICATE_LEAD", "explanation": "Matching email or company/contact already exists"}]
}
```

Note that `duplicate` counts duplicate rows **in addition** to their final disposition, so it can overlap `rejected`, `updated` or `skipped`. Invalid row codes include `INVALID_DATA`, `DUPLICATE_LEAD`, `UNIQUE_CONFLICT`. `update_existing` only overwrites nonempty CSV fields; empty lines are counted `skipped`.

## Module 2 Â· Lead Intelligence

| Method | Endpoint | Body | Successful response | Errors |
|---|---|---|---|---|
| POST | `/api/intelligence/{lead_id}/analyze` | none | 201 `IntelligenceRead` saved analysis | 404 lead absent |
| GET | `/api/intelligence/{lead_id}` | none | 200 latest `IntelligenceRead` | 404 lead/analysis absent |

`IntelligenceRead` fields: `insight_id`, `lead_id`, `company_summary` (string), `industry_context` (string), `potential_needs` (string[]), `potential_opportunities` (string[]), `observations` (string[]), `information_gaps` (string[]), `qualification_score` (0â€“100), `qualification_band` (`Very Low/Low/Medium/High/Very High`), `contributing_factors` (`Factor[]`), `methodology`, `created_at`.

`Factor` structure: `{"name":"Email available","points":20,"max_points":20,"explanation":"Email supplied"}`. All intelligence is based strictly on existing stored fields and general, non-company-specific templates.

## Module 3 Â· Outreach drafts

| Method | Endpoint | Body / query | Successful response | Errors |
|---|---|---|---|---|
| POST | `/api/outreach/generate` | `OutreachCreate` JSON | 201 `OutreachRead` | 404 lead absent, 422 invalid enum |
| GET | `/api/outreach/leads/{lead_id}/drafts` | `limit=20` max 100 | 200 `OutreachRead[]` newest first | 404 lead absent |

**OutreachCreate example**:

```json
{
  "lead_id": 1,
  "tone": "Professional",
  "communication_goal": "Discovery call",
  "email_length": "Medium"
}
```

Tones: `Professional`, `Friendly`, `Concise`, `Persuasive`. Goals: `Discovery call`, `Introduction`, `Follow-up`, `Meeting request`, `Re-engagement`. Length: `Short`, `Medium`, `Long`.

**OutreachRead fields**: `campaign_id`, `lead_id`, `email_subject`, `email_content`, `tone`, `communication_goal`, `email_length`, `provider` (`local-template` or `openai`), `is_mock` (boolean), `campaign_status` (`DRAFT`), `created_at`. Example partial: `{"campaign_id": 3,"lead_id":1,"email_subject":"Exploring your priorities | Northstar Retail","email_content":"Hello ...","tone":"Professional","communication_goal":"Discovery call","email_length":"Medium","provider":"local-template","is_mock":true,"campaign_status":"DRAFT","created_at":"..."}`.

**No send endpoint exists.** The local fallback always reports `is_mock=true` and the actual provider name.

## Module 4 Â· Priority scoring and conversion demonstration

| Method | Endpoint | Body | Successful response | Errors |
|---|---|---|---|---|
| POST | `/api/scoring/{lead_id}/score` | none | 201 `ScoringRead` saved score+recommendation | 404 lead absent |
| GET | `/api/scoring/{lead_id}` | none | 200 latest `ScoringRead` | 404 lead/score absent |
| GET | `/api/scoring/model/status` | none | 200 `ModelStatus` | â€“ |

**ScoringRead**: `score_id`, `lead_id`, `score` (0â€“100), `priority_band` (`Low`, `Medium`, `High`, `Critical`), `factors` (`Factor[]`), `conversion_probability` (0â€“1), `prediction_mode` (`demo_ml`, `heuristic_not_ml`, `observed_converted`), `model_version`, `recommended_action`, `recommendation_reason`, `recommendation_priority` (`Low/Medium/High`), `supporting_factors` (string[]), `suggested_outreach_goal`, `created_at`.

**ModelStatus**: `available` boolean, `mode`, `model_version`, `metrics` object or null, `notice`. Metrics when present: `accuracy`, `precision`, `recall`, `f1`, `roc_auc`, row counts, split seed and provenance. These are from real held-out evaluation on **synthetic** labels.

Example scoring response (illustrative numbers, **not** a real calculated claim):

```json
{
  "score_id": 1,
  "lead_id": 1,
  "score": 68.75,
  "priority_band": "High",
  "factors": [{"name": "Engagement", "points": 18.75, "max_points": 25, "explanation": "Recorded engagement 75/100"}],
  "conversion_probability": 0.64,
  "prediction_mode": "demo_ml",
  "model_version": "demo-logreg-v1",
  "recommended_action": "Send a contextual follow-up",
  "recommendation_reason": "The lead has already been contacted.",
  "recommendation_priority": "High",
  "supporting_factors": ["Contacted stage"],
  "suggested_outreach_goal": "Follow-up",
  "created_at": "2026-10-28T00:00:00Z"
}
```

This JSON is a **shape illustration**, not a complete actual result: production responses contain all seven factor entries and computed values. For verified API schemas and up-to-date request models, use the live Swagger page.

## Error envelope examples

```json
{"detail": "Lead not found"}
```

```json
{"detail": [{"type":"value_error","loc":["body","company_name"],"msg":"Value error, company_name cannot be blank", "input":" "}]}
```

FastAPI may include additional Pydantic error fields and formats depending on installed version. Error codes are stable within this implementation.


## Platform API extensions (v1.1)

The following endpoints extend the original four sales modules. All routes are registered in the FastAPI application.

### Authentication and access management

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/auth/login | Authenticate and obtain a session token |
| POST | /api/auth/login/browser | Browser login using an HTTP-only session cookie |
| GET | /api/auth/me | Return the current authenticated user |
| POST | /api/auth/logout | End the current session |
| GET | /api/access/requests | List access requests (admin only) |
| POST | /api/access/requests/{request_id}/approve | Approve an access request (admin only) |
| POST | /api/access/requests/{request_id}/reject | Reject an access request (admin only) |
| POST | /api/access/requests/{request_id}/revoke | Revoke access (admin only) |

Roles are sales and admin. Sales users are restricted to their own leads; administrators have broader access and can perform restricted access-management operations.

Local authentication uses JWT bearer tokens or the salesgenie_session HTTP-only cookie. JWT configuration requires SALESGENIE_JWT_SECRET with at least 32 characters. Do not commit or publish the secret.

### Google authentication

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/auth/google/start | Start Google OAuth |
| GET | /api/auth/google/callback | Handle the OAuth callback |
| POST | /api/auth/google/exchange | Exchange a handoff for an authentication result |
| POST | /api/auth/google/exchange/browser | Browser-oriented exchange |
| POST | /api/auth/google/status | Check Google authentication status |
| POST | /api/auth/google/status/browser | Browser-oriented status check |

Google authentication requires configured OAuth credentials. The flow uses state, nonce and PKCE checks; account access is subject to administrator approval. Missing configuration can result in HTTP 503.

### Lead export

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/leads/export | Export leads as a CSV attachment using the supported lead filters |

CSV exports respect lead ownership: sales users export their own leads, while administrators can export across owners. The export includes a UTF-8 BOM and protects against spreadsheet formula injection. The owner_id field is excluded.

### CRM integrations

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/crm/mappings/{provider} | Retrieve field mappings for a CRM provider |
| GET | /api/crm/preview/{provider}/{lead_id} | Preview a lead's CRM payload |
| POST | /api/crm/sync/{provider}/{lead_id} | Synchronize a lead with a CRM provider |
| POST | /api/crm/salesforce/pull | Pull records from Salesforce |
| GET | /api/crm/logs/{lead_id} | Retrieve CRM synchronization logs for a lead |

Supported provider identifiers are salesforce and hubspot. Sync operations default to dry-run mode (dry_run=true). Live synchronization requires explicit confirmation (confirm_live=true) and the required provider configuration and authorization.

Salesforce pull defaults to confirm_live=false and limit=200 (allowed range 1-1000). Keep CRM administrative credentials, including X-CRM-Admin-Key, private.

### Conversation intelligence and CRM activities

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/conversations/summarize | Summarize a meeting transcript; saving is optional |
| GET | /api/interactions | List saved interactions |
| GET | /api/interactions/{interaction_id} | Retrieve an interaction |
| POST | /api/crm/activities/{lead_id} | Create a CRM activity for a lead |
| GET | /api/crm/activities/{lead_id} | List CRM activities for a lead |
| POST | /api/crm/activities/{activity_id}/sync/{provider} | Synchronize an activity with a CRM provider |

Activity kinds are `call`, `meeting`, `task` and `note`. Activity synchronization defaults to dry-run mode; live synchronization requires explicit confirmation and provider configuration.

The transcript request requires 10-50,000 characters. The meeting type defaults to Discovery Call; saving the generated summary defaults to false.

### CRM deal stages

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/crm/deal-stages | Retrieve CRM deal-stage information |
| POST | /api/crm/deal-stages/{lead_id}/sync/{provider} | Synchronize a lead's deal-stage information |

Deal-stage synchronization defaults to dry-run mode. Live synchronization requires explicit confirmation and provider configuration.

### HubSpot integration

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/hubspot/connect | Initiate HubSpot connection |
| GET | /api/hubspot/oauth/callback | Handle HubSpot OAuth callback |
| POST | /api/hubspot/webhooks | Receive HubSpot webhook events |
| PUT | /api/hubspot/records/{kind}/{local_id} | Update a HubSpot record |
| GET | /api/hubspot/records/{kind} | List HubSpot records |
| GET | /api/hubspot/status | Retrieve integration status |
| GET | /api/hubspot/jobs | List synchronization jobs |
| POST | /api/hubspot/jobs/{job_id}/retry | Retry a synchronization job |
| POST | /api/hubspot/reconcile | Reconcile local and HubSpot records |

Local authentication mode currently disables the HubSpot router through a dependency. These registered endpoints, including the webhook endpoint, return HTTP 503 in this mode. Do not interpret route registration as proof that live HubSpot operations are available.

### Analytics

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/analytics/lead-details | Retrieve analytics for selected leads (lead_ids required, 1-100 IDs) |
| GET | /api/analytics/response-time | Retrieve response-time analytics |
| GET | /api/analytics/summary | Retrieve analytics summary (active_only=false by default) |

Analytics endpoints require authentication and apply the user's lead-access scope.
