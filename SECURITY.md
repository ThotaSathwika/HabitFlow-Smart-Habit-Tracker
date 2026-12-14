# Security Policy

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 2.x     | Yes       |
| 1.x     | No        |

## Reporting a Vulnerability

If you discover a security vulnerability in **HabitFlow AI**, please do **not** open a public issue with exploit details.

Instead, report it responsibly by opening a private security advisory on GitHub (**Security -> Advisories -> New draft security advisory**) with:

1. A description of the vulnerability and affected route or component.
2. Steps to reproduce or a minimal proof of concept.
3. Suggested remediation, if available.

We aim to acknowledge reports within 48 hours and release a fix as quickly as possible.

## Production Security Checklist

- Always set a strong, random `SECRET_KEY` via environment variables in production.
- Run with `FLASK_DEBUG=0` behind Gunicorn (`gunicorn app:app`) and HTTPS/TLS termination.
- Store SQLite/database backups securely outside version control.
