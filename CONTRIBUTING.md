# Contributing to TalentRoute

Thank you for helping improve TalentRoute. Contributions should be small, specific, and easy to review.

## Before starting

- Check existing issues and pull requests to avoid duplicate work.
- Open an issue for substantial features or architectural changes.
- Keep changes focused; do not mix unrelated cleanup with feature work.
- Do not commit secrets, personal data, database dumps, or environment files.

## Development setup

Requirements:

- Python 3.10+
- Node.js 20+
- npm
- uv
- PostgreSQL for database-backed work

Set up the project:

```bash
cp .env.example .env
uv sync
cd frontend
npm install
npm run build
cd ..
```

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for the complete workflow.

## Making changes

1. Create a focused branch from the active development branch.
2. Update implementation and directly related documentation.
3. Add or update tests when behavior is introduced or fixed.
4. Run the narrowest relevant validation first.
5. Review the final diff for accidental or sensitive files.

### Frontend

Run from `frontend/`:

```bash
npm run lint
npm run build
```

Follow the existing React and JSX patterns. Prefer accessible HTML, semantic labels, and keyboard-friendly controls.

### Backend

Run the API locally:

```bash
uv run uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Verify API changes through `/docs` or targeted HTTP requests. Database URL changes must remain compatible with SQLAlchemy and must not contain credentials in committed files.

### Data and models

Keep generated datasets and model artifacts separate from source changes unless an artifact update is intentional. Document model input/output changes and reproducible training commands.

## Commit format

Use concise imperative commit subjects:

```text
Add API health response model
Fix mobile navigation overflow
Document PostgreSQL setup
```

Include a short body when the reason or affected behavior needs context.

## Pull requests

A pull request should include:

- A summary of the change
- The issue or requirement it addresses
- Validation commands and results
- Screenshots for visible UI changes
- Known limitations or follow-up work

Do not submit generated secrets or credentials, including values from `.env`, database URLs with passwords, or private API keys.
