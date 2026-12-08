
# Finance Tracker

A personal finance management web application built with Python and Flask. Track income and expenses, manage budgets, monitor savings goals, and view financial summaries through an interactive dashboard.

## Features

- **User Authentication:** Register, log in, and securely manage user sessions.
- **Transaction Management:** Add, edit, delete, search, and filter transactions.
- **Dashboard:** View financial summaries and interactive charts.
- **Budget Management:** Create and manage monthly category budgets.
- **Savings Goals:** Set savings targets and track progress.
- **Recurring Transactions:** Manage recurring financial transactions.
- **CSV Import and Export:** Import transaction data and export records.
- **PDF Reports:** Generate downloadable financial reports.
- **Admin Panel:** Manage users, categories, budgets, and audit logs.
- **REST API:** Health-check endpoint for application monitoring.
- **API Documentation:** Swagger UI powered by Flasgger.
- **Monitoring:** Prometheus metrics endpoint and optional Sentry error monitoring.
- **Security:** CSRF protection, password-based authentication, role-based access, and rate limiting.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite / SQLAlchemy |
| Authentication | Flask-Login |
| Forms and CSRF | Flask-WTF |
| Database Migrations | Flask-Migrate |
| Rate Limiting | Flask-Limiter |
| API Documentation | Flasgger / Swagger |
| Charts | Chart.js |
| Scheduling | APScheduler |
| Production Server | Gunicorn |
| Testing | Pytest |
| Monitoring | Prometheus, Sentry SDK |

## Project Structure

```text
finance-tracker/
├── app/
│   ├── routes/
│   ├── templates/
│   ├── static/
│   ├── database.py
│   ├── extensions.py
│   └── __init__.py
├── migrations/
├── tests/
├── docs/
├── config.py
├── run.py
├── requirements.txt
├── README.md
├── API_DOCS.md
└── CONTRIBUTING.md
```

## Prerequisites

- Python 3.11 or later
- Git
- pip

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/shamruthharish/finance-tracker.git
cd finance-tracker
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root.

Example:

```env
SECRET_KEY=replace-with-a-secure-random-secret
DATABASE_URL=sqlite:///finance_tracker.db
RATELIMIT_STORAGE_URI=memory://
```

Use a unique, securely generated secret key. Do not commit `.env` or production credentials to Git.

Optional Sentry monitoring can be configured using the DSN setting supported by the application.

### 6. Apply database migrations

```bash
flask db upgrade
```

### 7. Run the application

```bash
python run.py
```

Open the application at:

http://127.0.0.1:5001

## API Documentation

Swagger UI:

http://127.0.0.1:5001/apidocs/

OpenAPI specification:

http://127.0.0.1:5001/apispec_1.json

### Health Check

```http
GET /api/health
```

Returns application and database health information.

See [API_DOCS.md](API_DOCS.md) for more details.

## Testing

Run the complete automated test suite:

```bash
pytest
```

Run tests with a concise output:

```bash
pytest -q
```

## Production Deployment

The application can be served using Gunicorn:

```bash
gunicorn --workers 2 --bind 0.0.0.0:5001 "app:create_app()"
```

Before production deployment:

- Set a strong `SECRET_KEY`.
- Configure a production database.
- Use shared storage for rate limiting when running multiple workers.
- Configure background scheduler execution to avoid duplicate jobs across workers.
- Use HTTPS and secure production settings.
- Configure monitoring and backups.

## Documentation

- [API Documentation](API_DOCS.md)
- [Contribution Guidelines](CONTRIBUTING.md)
- Architecture and technical documentation: `docs/`

## Contributing

Contributions, bug reports, and suggestions are welcome.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting changes.

## License

No license has been specified yet. All rights are reserved unless a license is added to this repository.
## Live Deployment

Finance Tracker is deployed on Render.

**Public URL:** https://finance-tracker-9hen.onrender.com

### Deployment Services
- Web Application: Render Docker Web Service
- Database: Render PostgreSQL
- Rate Limiting: Render Key Value
- Application Server: Gunicorn

### Docker Deployment

Build and start all services:

```bash
docker compose up --build -d
