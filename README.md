<div align="center">

# HabitFlow AI — Smart Habit Tracker

**A full-stack habit tracking, analytics, journaling, and gamification control center built with Flask, SQLite, Bootstrap 5, and Chart.js.**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0.3-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/SQLite-SQLAlchemy-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlalchemy.org/)
[![Chart.js](https://img.shields.io/badge/Chart.js-4.4.1-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)](https://www.chartjs.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-00d2ff?style=for-the-badge)](LICENSE)

</div>

---

## Preview

![HabitFlow Control Center](docs/screenshots/dashboard.png)

---

## Features

- **Control Center Dashboard:** Centered animated `DAILY FLOW` SVG progress ring, `Today's Protocols` one-click AJAX check-ins (`+20 XP`), `Daily Transmission` quotes, XP Level progress bar, and an 84-day (12-week) consistency heatmap.
- **Interactive Progress Visualizations:** Filterable `Weekly Progress` (Bar/Line), `30-Day Trend` (Line/Bar), and `Habit Distribution` (Pie / Monthly Consistency) charts with date-range pickers, habit & category dropdowns, goal benchmark toggles, and interactive legend pills (`Show all` / `Hide all`).
- **Habit Protocol Management:** Create, edit, delete, filter, and track protocols across 9 categories (`Fitness`, `Reading`, `Meditation`, `Coding`, `Water Intake`, `Sleep`, `Journaling`, `Learning`, `Other`) with `Streak`, `Quantity`, and `Duration` goal types.
- **Analytics & Missed Habit Diagnostics:** Dynamic KPI cards (`Total Completions`, `This Week`, `Active Habits`, `Consistency %`), category completion rates, weekday vs. weekend adherence diagnostics, and productivity scoring.
- **5-Level Mood Reflection Journal:** Date-selectable reflection log (`entry_date`) with a 5-level emoji mood selector (`Awful`, `Down`, `Okay`, `Good`, `Great`), mood counters, and `+15 XP` rewards.
- **Gamification & Achievements:** Earn `+20 XP` per completed habit and `+15 XP` per reflection entry to level up and unlock 8 milestone badges (`First Step`, `On a Roll`, `Week Warrior`, `Iron Will`, `Rising Star`, `Habit Architect`, `Multitasker`, `Reflective Mind`).
- **Themes, Smart Reminders & Exports:** Switch between Futuristic Dark Glass and Frosted Light Glass themes, configure daily reminder notifications, and export logs (`/export/csv`) or summary reports (`/export/report`).

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Backend** | Python 3.11+, Flask 3.0, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt, Gunicorn |
| **Database** | SQLite (`instance/habitflow.db`) |
| **Frontend** | HTML5 (Jinja2), CSS3 (Glassmorphism Dark/Light themes), Bootstrap 5.3, JavaScript (ES6), Chart.js 4.4, FontAwesome 6 |
| **Testing & Packaging** | `unittest`, `pyproject.toml`, Docker, GitHub Actions |

---

## Project Structure

```text
HabitFlow-Smart-Habit-Tracker/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md          # Standardized bug report template
│   │   └── feature_request.md     # Standardized feature proposal template
│   ├── workflows/
│   │   └── ci.yml                 # Automated unittest CI pipeline
│   └── PULL_REQUEST_TEMPLATE.md   # PR review checklist
├── docs/
│   └── screenshots/
│       └── dashboard.png          # Control Center preview screenshot
├── static/
│   ├── css/style.css              # Glassmorphism UI, neon accents, SVG rings & themes
│   └── js/script.js               # Interactive Chart.js visualizations & AJAX toggles
├── templates/
│   ├── base.html                  # Responsive sidebar shell & toast container
│   ├── login.html                 # Sign-in + One-Click Demo Account
│   ├── register.html              # Account registration
│   ├── dashboard.html             # Control Center ring, protocols, visualizations & heatmap
│   ├── habits.html                # Protocol CRUD, category filters & snapshot ring
│   ├── analytics.html             # System KPIs, trend charts & missed diagnostics
│   ├── journal.html               # Date-selectable reflection log & 5-level emoji moods
│   ├── achievements.html          # Level banner & 8-badge progression gallery
│   └── settings.html              # Profile, reminders, theme switch, exports & data reset
├── tests/
│   └── test_app.py                # Automated Flask unit & API integration tests
├── app.py                         # Application factory, SQLAlchemy models & HTTP/JSON routes
├── requirements.txt               # Pinned Python dependencies
├── pyproject.toml                 # Project metadata & linter/test configuration
├── Dockerfile                     # Containerized production image
├── .dockerignore                  # Docker build exclusions
├── Makefile                       # Common dev, test, lint & production targets
├── Procfile                       # PaaS Gunicorn process declaration
├── render.yaml                    # Render Blueprint deployment config
├── .env.example                   # Sample environment variable configuration
├── .editorconfig                  # Consistent cross-IDE formatting rules
├── .gitignore                     # Excluded build, cache, venv & DB files
├── CHANGELOG.md                   # Release history
├── CODE_OF_CONDUCT.md             # Community standards
├── CONTRIBUTING.md                # Contributor setup & PR workflow
├── SECURITY.md                    # Vulnerability reporting guidelines
└── LICENSE                        # MIT License
```

---

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/ThotaSathwika/HabitFlow-Smart-Habit-Tracker.git
cd HabitFlow-Smart-Habit-Tracker
```

### 2. Set Up Virtual Environment & Dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Environment & Run

```bash
cp .env.example .env
python app.py
```

Open **`http://127.0.0.1:5001`** in your browser. On first launch, a seeded demo account is created automatically:

- **Email:** `test@example.com`
- **Password:** `password`
- Or click **One-Click Demo Account** on `/login`.

---

## Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `SECRET_KEY` | `habitflow-futuristic-secret-key-2026` | Flask session signing key (override in production) |
| `FLASK_DEBUG` | `1` | Set to `0` in production environments |
| `PORT` | `5001` | HTTP server port |
| `HABITFLOW_SKIP_AUTO_SEED` | unset | Set to `1` to disable automatic demo data seeding |

---

## API & Export Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/habits/<id>/toggle` | Toggle today's completion status, award XP, and evaluate badges |
| `GET` | `/api/progress-visualizations` | Filterable JSON series (`start`, `end`, `habit_id`, `category`) |
| `GET` | `/api/analytics` | Summary metrics for weekly, category, and habit comparisons |
| `POST` | `/api/theme` | Persist `dark` or `light` UI theme preference |
| `GET` | `/export/csv` | Download complete habit completion logs as CSV |
| `GET` | `/export/report` | Download comprehensive habit & journal summary report |

---

## Running Tests & Deployment

```bash
# Run automated unit tests
python -m unittest discover -s tests -v

# Production WSGI server
gunicorn --bind 0.0.0.0:5001 app:app

# Or build and run with Docker
docker build -t habitflow-ai .
docker run -p 5001:5001 -e SECRET_KEY="your-secret-key" habitflow-ai
```

---

## Contributing & Security

- Please read [CONTRIBUTING.md](CONTRIBUTING.md) and our [Code of Conduct](CODE_OF_CONDUCT.md) before submitting pull requests.
- To report a security issue, see [SECURITY.md](SECURITY.md).

## License

This project is licensed under the [MIT License](LICENSE).
