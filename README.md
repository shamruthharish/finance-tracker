
# Finance Tracker

A simple command-line application built using Python.

## Features

- Add expenses
- Specify expense amount
- Specify expense category
- Display expense commands
- Command-line interface using argparse

## Technologies Used

- Python
- argparse
- Git
- GitHub

## How to Run

Clone the repository and open the project folder.

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it on macOS:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the help command:

```bash
python app/main.py --help
```

Add an expense:

```bash
python app/main.py add --amount 500 --category Food
```

List expenses:

```bash
python app/main.py list
```
![Coverage](https://img.shields.io/badge/coverage-90%25-brightgreen)
## Day 28 — Performance and Monitoring

### Database Index Optimization

Added a composite database index:

- Index: `ix_transactions_user_id_transaction_date`
- Table: `transactions`
- Columns: `user_id`, `transaction_date`
- Migration: `573de6a37195_add_transaction_user_date_composite_.py`

This index optimizes transaction listing queries that filter by user and sort by transaction date.

### Query Performance Measurement

Test query:

```sql
SELECT *
FROM transactions
WHERE user_id = :user_id
ORDER BY transaction_date DESC
LIMIT 10 OFFSET 0;
```

Test environment: SQLite
Test user: ID 1
Transactions for test user: 11
Executions: 200

| Measurement | Before Index | After Index |
|---|---:|---:|
| Total execution time | 0.010150 seconds | 0.008672 seconds |
| Average execution time | 0.050751 ms | 0.043360 ms |

### Query Plan Comparison

Before:
- Used `ix_transactions_user_id`.
- Required a temporary B-tree for sorting.

After:
- Used `ix_transactions_user_id_transaction_date`.
- No temporary B-tree required.

The measured average execution time decreased by approximately 14.6%. This is a small-data test, so the timing is indicative rather than a guaranteed production performance improvement.
### Application Monitoring

#### Prometheus Metrics

Prometheus monitoring is integrated using `prometheus-client==0.26.0`.

Metrics are exposed through:

- Endpoint: `/metrics`
- HTTP request counter: `finance_tracker_http_requests_total`
- Request duration histogram: `finance_tracker_http_request_duration_seconds`

The metrics endpoint was tested successfully and returned HTTP 200.

#### Sentry Error Tracking

Sentry SDK version `3.0.2` is integrated with Flask.

Configure the following environment variable in `.env`:

```text
SENTRY_DSN=your_sentry_dsn_here
```

Sentry reporting activates when a valid DSN is configured. The DSN is kept outside source control.

### Validation

- Prometheus endpoint verification: Passed
- Existing automated test suite: 93 passed
- Python compilation checks: Passed
- Git whitespace check: Passed
## Dedicated Scheduler Deployment

The web application and scheduled jobs run as separate Docker Compose services.

### Services
- `web`: Flask application served by Gunicorn.
- `scheduler`: Dedicated APScheduler process.
- `redis`: Shared rate-limit storage.

### Scheduled Jobs

All times use Asia/Kolkata timezone.

| Job | Schedule |
|---|---|
| Daily budget summary | Every day at 9:00 AM |
| Monthly budget alert | First day of each month at 9:05 AM |
| Recurring transactions | Every day at 9:10 AM |

### Start the Application

```bash
docker compose up --build -d
## Dedicated Scheduler Deployment

The web application and scheduled jobs run as separate Docker Compose services.

### Services
- `web`: Flask application served by Gunicorn.
- `scheduler`: Dedicated APScheduler process.
- `redis`: Shared rate-limit storage.

### Scheduled Jobs

All times use the Asia/Kolkata timezone.

| Job | Schedule |
|---|---|
| Daily budget summary | Every day at 9:00 AM |
| Monthly budget alert | First day of each month at 9:05 AM |
| Recurring transactions | Every day at 9:10 AM |

### Start the Application

Make sure Docker Desktop is running:

```bash
docker compose up --build -d
```

### Verify Services

```bash
docker compose ps
docker compose logs scheduler
docker compose logs web
curl http://localhost:5001/api/health
```

### Stop the Application

```bash
docker compose down
```

### Production Notes

- Run exactly one scheduler instance.
- Do not scale the scheduler service to multiple replicas.
- Web workers can be scaled independently.
- Both services share the persistent database volume.
- Configure environment variables and secrets securely.
## Shared Rate-Limit Storage

The application uses Flask-Limiter to protect POST endpoints. Development uses in-memory storage by default. Production should use Redis so rate limits are shared across multiple Gunicorn workers.

### Environment Variable

Configure `RATELIMIT_STORAGE_URI`:

| Environment | Value |
|---|---|
| Development | `memory://` |
| Docker Compose production | `redis://redis:6379/0` |
| Local production with Redis | `redis://localhost:6379/0` |

Example `.env` configuration for local development:

```env
RATELIMIT_STORAGE_URI=memory://

## Shared Rate-Limit Storage

The application uses Flask-Limiter to protect POST endpoints. Development uses in-memory storage by default. Production should use Redis so rate limits are shared across multiple Gunicorn workers.

### Environment Variable

Configure `RATELIMIT_STORAGE_URI`:

| Environment | Value |
|---|---|
| Development | `memory://` |
| Docker Compose production | `redis://redis:6379/0` |
| Local production with Redis | `redis://localhost:6379/0` |

Example `.env` configuration for local development:

```env
RATELIMIT_STORAGE_URI=memory://
```

Docker Compose configures the web and scheduler services to use Redis:

```env
RATELIMIT_STORAGE_URI=redis://redis:6379/0
```

For production, ensure Redis is running and use a secured Redis connection where required. Do not commit credentials or secrets to source control.

### Verification

- Confirmed Redis is healthy in Docker Compose.
- Confirmed Flask-Limiter initializes with `RedisStorage`.
- Confirmed two Gunicorn workers start successfully.
- Tested the login limit: the first 10 POST attempts returned HTTP 200, and attempt 11 returned HTTP 429.
