# Finance Tracker - Technical Debt Review

## High Priority

### 1. Category Data Isolation
- Categories are currently global rather than user-owned.
- Review category ownership and prevent unintended cross-user changes.
- Ensure all category operations respect user permissions.

### 2. Financial Precision
- Transaction and budget amounts currently use Float.
- Migrate financial values to Decimal/Numeric.
- Update calculations, CSV import/export, and tests accordingly.

## Medium Priority

### 3. Background Scheduler
- APScheduler starts through the Flask application factory.
- Multiple production workers could start duplicate scheduled jobs.
- Move scheduling to a dedicated process or service.

### 4. Rate Limiting Storage
- The current default rate-limit storage is memory-based.
- Configure shared storage for multi-worker production deployments.

### 5. Health Check
- The current /api/health endpoint reports application status and uptime.
- Add a database connectivity/readiness check.

### 6. CSV Import Validation
- Review numeric parsing and financial precision.
- Add tests for invalid amounts, dates, and malformed rows.

## Low Priority

### 7. Code Cleanup
- Remove redundant imports and unused code.
- Improve consistency and formatting across route files.

### 8. Documentation
- Update README.md with actual Flask setup and run instructions.
- Document environment variables, migrations, tests, and deployment.

## Planned Features

### 9. Recurring Transactions
- Support daily, weekly, monthly, and yearly recurrence.
- Allow users to set start and end dates.
- Prevent duplicate transactions during scheduled execution.

### 10. Savings Goal Tracking
- Allow users to create savings goals.
- Store target amounts and target dates.
- Display progress toward each goal.
