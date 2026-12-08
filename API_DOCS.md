
# Finance Tracker API Documentation

## 1. Overview

Finance Tracker is a Flask-based personal finance management application.

It provides a health-check API and application routes for managing transactions, budgets, savings goals, authentication, and administration.

API documentation is configured using Flasgger.

## 2. Base URL

Local development:

`http://127.0.0.1:5001`

## 3. Swagger Documentation

Swagger UI:

`http://127.0.0.1:5001/apidocs/`

OpenAPI specification:

`http://127.0.0.1:5001/apispec_1.json`

## 4. Health Check API

### GET /api/health

Checks application availability and database connectivity.

**Authentication:** Not required.

**Success response: HTTP 200 OK**

Example:

```json
{
  "status": "healthy",
  "database": "connected",
  "uptime_seconds": 120
}
```

**Database unavailable: HTTP 503 Service Unavailable**

Example:

```json
{
  "status": "unhealthy",
  "database": "disconnected",
  "uptime_seconds": 120
}
```

The `uptime_seconds` field indicates the number of seconds since application startup.

## 5. Main Application Routes

These are application pages and form routes, not necessarily REST API endpoints.

| Route | Purpose |
|---|---|
| `/register` | User registration |
| `/login` | User login |
| `/logout` | User logout |
| `/dashboard/` | Financial dashboard |
| `/transactions/` | View transactions |
| `/transactions/add` | Add a transaction |
| `/budgets/` | Manage budgets |
| `/goals/` | Manage savings goals |
| `/import` | Import CSV data |
| `/export` | Export CSV data |
| `/export/pdf` | Export PDF report |
| `/metrics` | Prometheus application metrics |

## 6. Authentication and Security

- Login is required for protected financial features.
- CSRF protection is enabled for form submissions.
- Rate limiting protects selected POST endpoints.
- Administrative routes require administrator authorization.
- Sensitive configuration values must be stored in environment variables.
- Never expose application secrets or database credentials.

## 7. HTTP Status Codes

Common application responses include:

| Status | Meaning |
|---|---|
| 200 | Request successful |
| 400 | Bad request |
| 403 | Forbidden |
| 404 | Resource not found |
| 429 | Too many requests |
| 500 | Internal server error |
| 503 | Service unavailable |

The health-check endpoint specifically uses HTTP 200 and HTTP 503.

## 8. Testing

Run the automated test suite:

```bash
pytest -q
```

## 9. Related Documentation

- Project setup and features: `README.md`
- Contribution guidelines: `CONTRIBUTING.md`
- Architecture documentation: `docs/`
