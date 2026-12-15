# Security Policy

## Reporting a vulnerability

Do not publish an unresolved security vulnerability in a public issue or discussion.

If the repository is hosted on GitHub, use its private vulnerability reporting feature. If private reporting is unavailable, contact the repository maintainer through the maintainer identity listed on the project repository and request a private channel.

Please include:

- A clear description of the issue
- Affected component and version or commit
- Reproduction steps or a proof of concept
- Expected impact
- Any proposed mitigation

Avoid accessing accounts or data that do not belong to you. Do not run destructive tests against production deployments.

## Supported development status

TalentRoute is currently in active development. Authentication, database, and API features should be treated as incomplete until they are explicitly described as production-ready.

## Security-sensitive configuration

Keep these values outside source control:

- `DATABASE_URL`
- `SECRET_KEY`
- Authentication and API credentials
- Production environment variables
- Database exports and personal datasets

Use `.env.example` only for variable names and non-secret examples. Deployments should use platform-managed environment variables.
