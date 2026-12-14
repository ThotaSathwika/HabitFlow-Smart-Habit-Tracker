# Contributing to HabitFlow AI

Thank you for your interest in contributing to **HabitFlow AI | Smart Habit Tracker**!

## Development Setup

1. Fork the repository and clone your fork locally:
   ```bash
   git clone https://github.com/ThotaSathwika/HabitFlow-Smart-Habit-Tracker.git
   cd HabitFlow-Smart-Habit-Tracker
   ```
2. Create a Python virtual environment and install dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Copy the environment template and start the development server:
   ```bash
   cp .env.example .env
   python app.py
   ```
   The app will start at `http://127.0.0.1:5001`.

## Running Tests

Always run the full automated test suite before opening a pull request:

```bash
python -m unittest discover -s tests -v
```

## Coding Guidelines

- Follow PEP 8 style conventions for Python code in `app.py` and `tests/`.
- Keep Jinja2 templates clean, responsive, and compatible with both `dark` and `light` themes.
- Avoid committing local virtual environments (`venv/`), SQLite databases (`instance/*.db`), or `.env` secrets.
- Add or update unit tests in `tests/test_app.py` whenever modifying routes, models, or API payloads.

## Pull Request Process

1. Create a descriptive branch (`feat/streak-reminders`, `fix/chart-filter`, `docs/readme-update`).
2. Verify all unit tests pass cleanly with zero failures.
3. Fill out `.github/PULL_REQUEST_TEMPLATE.md` with clear context and screenshots for UI changes.
