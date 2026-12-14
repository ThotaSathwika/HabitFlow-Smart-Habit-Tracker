# HabitFlow AI | Smart Habit Tracker

A full-stack, futuristic habit tracking web application built with **Flask**, **SQLite**, **Bootstrap 5**, and **Chart.js**, featuring a responsive glassmorphism UI, animated progress rings, streak analytics, gamified XP/badges, mood journaling, and CSV/report exports.

## Features

- **Authentication & User Sessions:** Secure registration, login, logout, password hashing with `Flask-Bcrypt`, and session management via `Flask-Login`.
- **Control Center Dashboard:** Centered animated `DAILY FLOW` progress ring, `Today's Protocols` one-click AJAX check-ins (`+20 XP`), `Daily Transmission` quotes, XP Level progress bar, and a 12-week activity heatmap.
- **Interactive Progress Visualizations:** Filterable `Weekly Progress (Bar/Line)`, `30-Day Trend (Line/Bar)`, and `Habit Distribution (Pie)` charts with date-range pickers, habit/category filters, interactive legend toggles (`Show all`/`Hide all`), and goal benchmark lines (`/api/progress-visualizations`).
- **Habit Management:** Create, edit, delete, filter, and toggle daily protocols across 9 categories (`Fitness`, `Reading`, `Meditation`, `Coding`, `Water Intake`, `Sleep`, `Journaling`, `Learning`, `Other`) with `Streak`, `Quantity`, or `Duration` goals.
- **Daily Streak & Analytics System:** Automatic current streak, longest streak, weekday vs weekend consistency breakdown, category/habit comparisons, productivity score, and missed-habit diagnostics.
- **Gamification & Achievements:** Earn `+20 XP` per completed habit and `+15 XP` per journal entry, level up continuously, and unlock 8 consistency badges (`First Step`, `On a Roll`, `Week Warrior`, `Iron Will`, `Rising Star`, `Habit Architect`, `Multitasker`, `Reflective Mind`).
- **Reflection Journal:** Date-selectable daily reflection log with a 5-level emoji mood scale (`Awful`, `Down`, `Okay`, `Good`, `Great`) and mood breakdown counters.
- **Exports & Settings:** Download habit logs as CSV (`/export/csv`) or full summary reports (`/export/report`), toggle dark/light glassmorphism themes, configure reminders, or reset account data.

## Tech Stack

- **Backend:** Python 3, Flask, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt, Gunicorn
- **Database:** SQLite
- **Frontend:** HTML5, CSS3 (Glassmorphism + Dark/Light themes), Bootstrap 5, JavaScript, Chart.js, FontAwesome

## Project Structure

```text
.
├── .github/workflows/ci.yml   # Automated unittest CI workflow
├── static/
│   ├── css/style.css          # Glassmorphism UI, neon accents, rings, heatmap, themes
│   └── js/script.js           # Chart.js charts, AJAX toggles, theme switch, toasts
├── templates/
│   ├── base.html              # Responsive sidebar layout & toast container
│   ├── login.html             # Sign-in + One-Click Demo Login
│   ├── register.html          # Account registration
│   ├── dashboard.html         # KPI rings, charts, today's focus, 12-week heatmap
│   ├── habits.html            # Habit CRUD, category filters & snapshot ring
│   ├── analytics.html         # Weekly, category, habit-wise & missed diagnostics
│   ├── journal.html           # Daily reflections & mood tracking
│   ├── achievements.html      # XP level progress & badge gallery
│   └── settings.html          # Profile, reminders, theme, exports & data reset
├── tests/
│   └── test_app.py            # Automated route & feature test suite
├── app.py                     # Flask application, SQLAlchemy models & API routes
├── requirements.txt           # Python dependencies
├── Procfile                   # Gunicorn entrypoint for PaaS deployment
├── render.yaml                # Render deployment blueprint
├── .env.example               # Sample environment variables
├── .gitignore                 # Git ignore rules
└── LICENSE                    # MIT License
```

## Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/ThotaSathwika/HabitFlow-Smart-Habit-Tracker.git
   cd HabitFlow-Smart-Habit-Tracker
   ```

2. **Create a virtual environment and install dependencies**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```
   Open [http://127.0.0.1:5001](http://127.0.0.1:5001) in your browser.

   On first launch, a demo account is seeded automatically:
   - **Email:** `test@example.com`
   - **Password:** `password`
   - Or click **One-Click Demo Account** on the login page.

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## Production Deployment

Run with Gunicorn:

```bash
gunicorn app:app
```

## License

This project is licensed under the [MIT License](LICENSE).
