# Changelog

All notable changes to **HabitFlow AI | Smart Habit Tracker** are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.0] - 2026-12-14

### Added
- **Control Center Dashboard:** Centered animated `DAILY FLOW` SVG progress ring, `Today's Protocols` one-click AJAX completion toggles, `DAILY TRANSMISSION` motivational quote card, and `LEVEL PROGRESS` widget.
- **Interactive Progress Visualizations (`/api/progress-visualizations`):** Filterable `Weekly Progress`, `30-Day Trend`, and `Habit Distribution` Chart.js panels with date-range pickers, habit/category dropdowns, chart-type switching, `Goals` target line toggle, goal chips, and clickable `Show all` / `Hide all` legend controls.
- **5-Level Mood Reflection Journal:** Entry date selector (`entry_date`) and 5-level emoji mood selector (`Awful`, `Down`, `Okay`, `Good`, `Great`) awarding `+15 XP` per entry.
- **8-Badge Gamification System:** Updated achievement milestones (`First Step`, `On a Roll`, `Week Warrior`, `Iron Will`, `Rising Star`, `Habit Architect`, `Multitasker`, `Reflective Mind`) with live progress bars and XP rewards.
- **Official Repository Structure & Tooling:** Added automated unit test suite (`tests/test_app.py`), `Dockerfile`, `Makefile`, `pyproject.toml`, `.editorconfig`, `Procfile`, `render.yaml`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, and GitHub issue/PR templates.

## [1.0.0] - 2026-05-14

### Added
- Initial Flask, SQLite, Flask-Login, and Chart.js habit tracking web application.
