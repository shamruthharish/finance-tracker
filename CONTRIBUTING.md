
# Contributing to Finance Tracker

Thank you for your interest in contributing to Finance Tracker!

## Development Setup

Clone the repository:

```bash
git clone https://github.com/shamruthharish/finance-tracker.git
cd finance-tracker
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root.

Configure the required environment variables, including the application secret key and database configuration.

Never commit `.env` files, passwords, secret keys, or database credentials.

## Running the Application

```bash
python run.py
```

Open http://127.0.0.1:5001 in your browser.

## Coding Guidelines

- Follow PEP 8 Python coding conventions.
- Use meaningful variable and function names.
- Keep routes, models, and templates organized.
- Validate user input.
- Preserve authentication, authorization, and CSRF protections.
- Add tests for new functionality.

## Running Tests

Run the test suite:

```bash
pytest -q
```

All existing tests should pass before submitting changes.

## Branching Guidelines

Create a separate branch for each feature or bug fix.

Example:

```bash
git checkout -b feature/your-feature-name
```

## Commit Guidelines

Use clear and descriptive commit messages.

Example:

```bash
git commit -m "Add transaction validation"
```

## Pull Request Process

1. Ensure your changes are tested.
2. Run `git diff --check`.
3. Push your branch to GitHub.
4. Open a pull request with a clear description.
5. Include relevant test results.

## Reporting Bugs

Use GitHub Issues to report bugs.

Include:
- Steps to reproduce the issue.
- Expected behavior.
- Actual behavior.
- Relevant error messages or screenshots.
