import csv
import io
import os
from datetime import date, datetime, timedelta

from flask import (
    Flask,
    Response,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_bcrypt import Bcrypt
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "habitflow-futuristic-secret-key-2026")
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
if os.environ.get("VERCEL"):
    app.config["SESSION_COOKIE_SECURE"] = True

basedir = os.path.abspath(os.path.dirname(__file__))
database_url = (
    os.environ.get("POSTGRES_URL")
    or os.environ.get("DATABASE_URL")
    or os.environ.get("DATABASE_URL_POOLED")
)
if database_url:
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
else:
    if os.environ.get("VERCEL"):
        sqlite_path = "/tmp/habitflow.db"
    else:
        instance_dir = os.path.join(basedir, "instance")
        os.makedirs(instance_dir, exist_ok=True)
        sqlite_path = os.path.join(instance_dir, "habitflow.db")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + sqlite_path
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "info"

HABIT_CATEGORIES = [
    "Fitness",
    "Reading",
    "Meditation",
    "Coding",
    "Water Intake",
    "Sleep",
    "Journaling",
    "Learning",
    "Other",
]

CATEGORY_META = {
    "Fitness": {"icon": "fa-dumbbell", "color": "#00e676"},
    "Reading": {"icon": "fa-book-open", "color": "#00d2ff"},
    "Meditation": {"icon": "fa-spa", "color": "#a78bfa"},
    "Coding": {"icon": "fa-code", "color": "#38bdf8"},
    "Water Intake": {"icon": "fa-droplet", "color": "#22d3ee"},
    "Sleep": {"icon": "fa-moon", "color": "#818cf8"},
    "Journaling": {"icon": "fa-feather-pointed", "color": "#fbbf24"},
    "Learning": {"icon": "fa-graduation-cap", "color": "#34d399"},
    "Other": {"icon": "fa-bolt", "color": "#f472b6"},
}

CHART_PALETTE = [
    "#00d2ff",
    "#00e676",
    "#818cf8",
    "#fbbf24",
    "#f472b6",
    "#38bdf8",
    "#34d399",
    "#a78bfa",
    "#fb7185",
]

MOTIVATIONAL_QUOTES = [
    ("You do not rise to the level of your goals. You fall to the level of your systems.", "James Clear"),
    ("Small habits compounded daily build extraordinary transformation.", "HabitFlow AI"),
    ("We are what we repeatedly do. Excellence, then, is not an act, but a habit.", "Aristotle"),
    ("Discipline is choosing between what you want now and what you want most.", "Abraham Lincoln"),
    ("Progress is never perfect. Show up today and protect your streak.", "HabitFlow AI"),
    ("Success is the sum of small efforts, repeated day in and day out.", "Robert Collier"),
    ("Every checkmark is a vote for the person you are becoming.", "James Clear"),
]

ACHIEVEMENT_CATALOG = [
    {
        "code": "first_completion",
        "name": "First Step",
        "description": "Complete your first habit check-in.",
        "icon": "fa-shoe-prints",
        "xp_reward": 25,
        "target": 1,
    },
    {
        "code": "streak_3",
        "name": "On a Roll",
        "description": "Maintain a 3-day consistency streak.",
        "icon": "fa-fire",
        "xp_reward": 50,
        "target": 3,
    },
    {
        "code": "streak_7",
        "name": "Week Warrior",
        "description": "Reach a 7-day daily streak.",
        "icon": "fa-shield-halved",
        "xp_reward": 100,
        "target": 7,
    },
    {
        "code": "streak_14",
        "name": "Iron Will",
        "description": "Achieve a 14-day unbroken streak.",
        "icon": "fa-dumbbell",
        "xp_reward": 150,
        "target": 14,
    },
    {
        "code": "level_5",
        "name": "Rising Star",
        "description": "Reach Level 5 through steady consistency.",
        "icon": "fa-star",
        "xp_reward": 150,
        "target": 5,
    },
    {
        "code": "first_habit",
        "name": "Habit Architect",
        "description": "Create your first active protocol.",
        "icon": "fa-compass-drafting",
        "xp_reward": 25,
        "target": 1,
    },
    {
        "code": "category_explorer",
        "name": "Multitasker",
        "description": "Track habits across 3 or more categories.",
        "icon": "fa-layer-group",
        "xp_reward": 75,
        "target": 3,
    },
    {
        "code": "journal_1",
        "name": "Reflective Mind",
        "description": "Write your first daily reflection in the journal.",
        "icon": "fa-feather-pointed",
        "xp_reward": 50,
        "target": 1,
    },
]


# ---------------------------------------------------------------------------
# Database Models
# ---------------------------------------------------------------------------
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    xp = db.Column(db.Integer, default=0)
    level = db.Column(db.Integer, default=1)
    theme = db.Column(db.String(10), default="dark")
    reminder_time = db.Column(db.String(10), default="08:30")
    reminders_enabled = db.Column(db.Boolean, default=True)
    quotes_enabled = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    habits = db.relationship("Habit", backref="author", lazy=True, cascade="all, delete-orphan")
    journals = db.relationship("JournalEntry", backref="author", lazy=True, cascade="all, delete-orphan")
    achievements = db.relationship("Achievement", backref="user", lazy=True, cascade="all, delete-orphan")


class Habit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    goal_type = db.Column(db.String(30), default="Streak")
    target_value = db.Column(db.String(40), default="Daily")
    reminder_time = db.Column(db.String(10), default="")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    logs = db.relationship("HabitLog", backref="habit", lazy=True, cascade="all, delete-orphan")


class HabitLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    habit_id = db.Column(db.Integer, db.ForeignKey("habit.id"), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    completed = db.Column(db.Boolean, default=False)
    note = db.Column(db.String(200), default="")


class JournalEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    content = db.Column(db.Text, nullable=False)
    mood = db.Column(db.String(20), nullable=False, default="Happy")
    date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)


class Achievement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    unlocked_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# ---------------------------------------------------------------------------
# Streak, Analytics & Gamification Helpers
# ---------------------------------------------------------------------------
def calculate_streaks_from_dates(completed_dates):
    """Return (current_streak, longest_streak) from a set of completed date objects."""
    if not completed_dates:
        return 0, 0

    sorted_dates = sorted(completed_dates)
    longest = 1
    run = 1
    for i in range(1, len(sorted_dates)):
        if (sorted_dates[i] - sorted_dates[i - 1]).days == 1:
            run += 1
            longest = max(longest, run)
        else:
            run = 1

    today = date.today()
    anchor = today if today in completed_dates else (today - timedelta(days=1))
    current = 0
    cursor = anchor
    while cursor in completed_dates:
        current += 1
        cursor -= timedelta(days=1)

    return current, longest


def get_habit_stats(habit):
    """Compute streaks, completion count, and missed days for a single habit."""
    completed_dates = {log.date for log in habit.logs if log.completed}
    current_streak, longest_streak = calculate_streaks_from_dates(completed_dates)
    today = date.today()
    start_date = min(habit.created_at.date(), *(completed_dates or [today]))
    total_days = max((today - start_date).days + 1, 1)
    window_days = min(total_days, 30)
    window_start = today - timedelta(days=window_days - 1)
    completed_in_window = sum(1 for d in completed_dates if d >= window_start)
    missed_in_window = max(window_days - completed_in_window, 0)
    completion_rate = round((completed_in_window / window_days) * 100)
    completed_today = today in completed_dates

    return {
        "habit": habit,
        "completed_today": completed_today,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "total_completions": len(completed_dates),
        "missed_count": missed_in_window,
        "completion_rate": completion_rate,
    }


def get_user_analytics(user):
    """Aggregate dashboard, chart, streak, and heatmap analytics for a user."""
    habits = Habit.query.filter_by(user_id=user.id).order_by(Habit.created_at.asc()).all()
    today = date.today()
    total_habits = len(habits)
    habit_stats = [get_habit_stats(h) for h in habits]
    completed_today = sum(1 for item in habit_stats if item["completed_today"])
    daily_rate = round((completed_today / total_habits) * 100) if total_habits else 0

    # Overall active days (days where user completed >= 1 habit)
    all_completed_dates = set()
    date_completion_counts = {}
    for h in habits:
        for log in h.logs:
            if log.completed:
                all_completed_dates.add(log.date)
                date_completion_counts[log.date] = date_completion_counts.get(log.date, 0) + 1

    overall_current_streak, overall_longest_streak = calculate_streaks_from_dates(all_completed_dates)

    # Weekly progress (rolling 7 days ending today)
    weekly_labels = []
    weekly_counts = []
    weekly_rates = []
    for offset in range(6, -1, -1):
        d = today - timedelta(days=offset)
        count = date_completion_counts.get(d, 0)
        weekly_labels.append(d.strftime("%a"))
        weekly_counts.append(count)
        weekly_rates.append(round((count / total_habits) * 100) if total_habits else 0)

    weekly_consistency = round(sum(weekly_rates) / 7) if total_habits else 0

    # Monthly consistency (last 30 days)
    monthly_completed = 0
    for offset in range(30):
        d = today - timedelta(days=offset)
        monthly_completed += date_completion_counts.get(d, 0)
    monthly_possible = max(total_habits * 30, 1)
    monthly_missed = max(monthly_possible - monthly_completed, 0) if total_habits else 0
    monthly_progress = round((monthly_completed / monthly_possible) * 100) if total_habits else 0

    # Category breakdown
    category_data = {}
    for item in habit_stats:
        cat = item["habit"].category
        category_data.setdefault(cat, []).append(item["completion_rate"])
    category_labels = list(category_data.keys())
    category_rates = [round(sum(vals) / len(vals)) for vals in category_data.values()]

    # Heatmap (84 days = 12 weeks)
    heatmap = []
    for offset in range(83, -1, -1):
        d = today - timedelta(days=offset)
        cnt = date_completion_counts.get(d, 0)
        ratio = (cnt / total_habits) if total_habits else 0
        if cnt == 0:
            intensity = 0
        elif ratio <= 0.25:
            intensity = 1
        elif ratio <= 0.50:
            intensity = 2
        elif ratio <= 0.75:
            intensity = 3
        else:
            intensity = 4
        heatmap.append({
            "date": d.strftime("%Y-%m-%d"),
            "display_date": d.strftime("%b %d"),
            "count": cnt,
            "intensity": intensity,
        })

    # Productivity score (0.0 - 10.0) & best habit
    productivity_score = round((daily_rate * 0.4 + weekly_consistency * 0.4 + monthly_progress * 0.2) / 10, 1)
    best_habit = max(habit_stats, key=lambda x: (x["completion_rate"], x["current_streak"]), default=None)
    most_missed = max(habit_stats, key=lambda x: x["missed_count"], default=None)

    # Quote of the day (Daily Transmission)
    quote_text, quote_author = MOTIVATIONAL_QUOTES[today.toordinal() % len(MOTIVATIONAL_QUOTES)]

    # Weekday vs Weekend adherence (last 30 days)
    weekday_done, weekday_possible = 0, 0
    weekend_done, weekend_possible = 0, 0
    if total_habits:
        for offset in range(30):
            d = today - timedelta(days=offset)
            cnt = date_completion_counts.get(d, 0)
            if d.weekday() >= 5:
                weekend_done += cnt
                weekend_possible += total_habits
            else:
                weekday_done += cnt
                weekday_possible += total_habits
    weekday_rate = round((weekday_done / weekday_possible) * 100) if weekday_possible else 0
    weekend_rate = round((weekend_done / weekend_possible) * 100) if weekend_possible else 0

    return {
        "total_habits": total_habits,
        "completed_today": completed_today,
        "daily_rate": daily_rate,
        "current_streak": overall_current_streak,
        "longest_streak": overall_longest_streak,
        "weekly_labels": weekly_labels,
        "weekly_counts": weekly_counts,
        "weekly_rates": weekly_rates,
        "weekly_consistency": weekly_consistency,
        "monthly_completed": monthly_completed,
        "monthly_missed": monthly_missed,
        "monthly_progress": monthly_progress,
        "category_labels": category_labels,
        "category_rates": category_rates,
        "habit_stats": habit_stats,
        "heatmap": heatmap,
        "productivity_score": productivity_score,
        "best_habit": best_habit["habit"].name if best_habit else "None yet",
        "most_missed_habit": most_missed["habit"].name if most_missed and most_missed["missed_count"] > 0 else "None",
        "total_completions": sum(date_completion_counts.values()),
        "weekday_rate": weekday_rate,
        "weekend_rate": weekend_rate,
        "quote": quote_text,
        "quote_author": quote_author,
    }


def get_progress_visualizations(user, start_date=None, end_date=None, habit_id=None, category=None):
    """Build filterable chart series, per-habit legends, goal progress pills, and KPI metrics."""
    today = date.today()
    end_d = end_date or today
    start_d = start_date or (end_d - timedelta(days=29))
    if start_d > end_d:
        start_d, end_d = end_d, start_d

    # Clamp maximum window to 180 days to prevent overly large payloads
    if (end_d - start_d).days > 179:
        start_d = end_d - timedelta(days=179)

    all_habits = Habit.query.filter_by(user_id=user.id).order_by(Habit.created_at.asc()).all()
    filtered_habits = []
    for h in all_habits:
        if habit_id and h.id != habit_id:
            continue
        if category and category != "All" and h.category != category:
            continue
        filtered_habits.append(h)

    num_days = (end_d - start_d).days + 1
    dates_in_range = [start_d + timedelta(days=i) for i in range(num_days)]

    # Build lookup of completed dates per filtered habit
    habit_completed_map = {}
    daily_totals = {d: 0 for d in dates_in_range}
    for h in filtered_habits:
        cset = {log.date for log in h.logs if log.completed and start_d <= log.date <= end_d}
        habit_completed_map[h.id] = cset
        for d in cset:
            daily_totals[d] = daily_totals.get(d, 0) + 1

    trend_labels = [d.strftime("%b %d") for d in dates_in_range]
    trend_counts = [daily_totals[d] for d in dates_in_range]
    active_count = len(filtered_habits)
    trend_rates = [round((daily_totals[d] / active_count) * 100) if active_count else 0 for d in dates_in_range]
    goal_line = [active_count for _ in dates_in_range]

    # Weekly bar slice: last 7 days ending at end_d
    week_dates = [end_d - timedelta(days=offset) for offset in range(6, -1, -1)]
    weekly_labels = [d.strftime("%a") for d in week_dates]
    weekly_counts = []
    for d in week_dates:
        cnt = 0
        for h in filtered_habits:
            if any(log.completed and log.date == d for log in h.logs):
                cnt += 1
        weekly_counts.append(cnt)

    # Per-habit series, goal pills, and pie distribution
    habit_series = []
    goal_pills = []
    distribution_labels = []
    distribution_counts = []
    distribution_colors = []
    for idx, h in enumerate(filtered_habits):
        color = CATEGORY_META.get(h.category, {}).get("color") or CHART_PALETTE[idx % len(CHART_PALETTE)]
        # Distinguish multiple habits in same category using palette fallback
        if idx > 0:
            color = CHART_PALETTE[idx % len(CHART_PALETTE)]
        cset = habit_completed_map[h.id]
        completed_in_range = len(cset)
        goal_pct = min(round((completed_in_range / max(num_days, 1)) * 100), 100)
        series_values = [1 if d in cset else 0 for d in dates_in_range]

        habit_series.append({
            "id": h.id,
            "name": h.name,
            "category": h.category,
            "color": color,
            "daily": series_values,
            "total": completed_in_range,
            "goal_pct": goal_pct,
        })
        goal_pills.append({
            "id": h.id,
            "name": h.name,
            "category": h.category,
            "completed": completed_in_range,
            "target_days": num_days,
            "pct": goal_pct,
            "color": color,
        })
        distribution_labels.append(h.name)
        distribution_counts.append(completed_in_range)
        distribution_colors.append(color)

    total_completions = sum(trend_counts)
    this_week = sum(weekly_counts)
    possible = max(active_count * num_days, 1)
    consistency_pct = round((total_completions / possible) * 100) if active_count else 0

    return {
        "start_date": start_d.isoformat(),
        "end_date": end_d.isoformat(),
        "num_days": num_days,
        "weekly_labels": weekly_labels,
        "weekly_counts": weekly_counts,
        "weekly_goal_line": [active_count for _ in week_dates],
        "trend_labels": trend_labels,
        "trend_counts": trend_counts,
        "trend_rates": trend_rates,
        "goal_line": goal_line,
        "distribution_labels": distribution_labels,
        "distribution_counts": distribution_counts,
        "distribution_colors": distribution_colors,
        "habit_series": habit_series,
        "goal_pills": goal_pills,
        "kpis": {
            "total_completions": total_completions,
            "this_week": this_week,
            "active_habits": active_count,
            "consistency_pct": consistency_pct,
        },
    }


def evaluate_achievements(user):
    """Check and award any newly unlocked achievements for the user."""
    analytics = get_user_analytics(user)
    journal_count = JournalEntry.query.filter_by(user_id=user.id).count()
    categories_count = len(analytics["category_labels"])
    best_streak = max([analytics["longest_streak"]] + [h["longest_streak"] for h in analytics["habit_stats"]], default=0)

    metrics = {
        "first_habit": analytics["total_habits"],
        "first_completion": analytics["total_completions"],
        "streak_3": best_streak,
        "streak_7": best_streak,
        "streak_14": best_streak,
        "category_explorer": categories_count,
        "journal_1": journal_count,
        "level_5": user.level,
    }

    existing_codes = {a.code for a in Achievement.query.filter_by(user_id=user.id).all()}
    newly_unlocked = []

    for badge in ACHIEVEMENT_CATALOG:
        code = badge["code"]
        if code not in existing_codes and metrics.get(code, 0) >= badge["target"]:
            ach = Achievement(
                code=code,
                name=badge["name"],
                description=badge["description"],
                user_id=user.id,
            )
            db.session.add(ach)
            user.xp += badge["xp_reward"]
            newly_unlocked.append(badge["name"])

    user.level = 1 + (user.xp // 100)
    db.session.commit()
    return newly_unlocked, metrics


def get_xp_progress(user):
    """Return XP progress within current level (0-100)."""
    xp_in_level = user.xp % 100
    return {
        "xp": user.xp,
        "level": user.level,
        "xp_in_level": xp_in_level,
        "xp_needed": 100 - xp_in_level,
    }


@app.context_processor
def inject_globals():
    xp_info = get_xp_progress(current_user) if current_user.is_authenticated else None
    return dict(habit_categories=HABIT_CATEGORIES, category_meta=CATEGORY_META, xp_info=xp_info)


# ---------------------------------------------------------------------------
# Routes: Authentication
# ---------------------------------------------------------------------------
_db_initialized = False


@app.before_request
def ensure_db_ready():
    """Ensure tables and demo account exist on cold-start serverless instances."""
    global _db_initialized
    if not _db_initialized and not app.config.get("TESTING"):
        if os.environ.get("HABITFLOW_SKIP_AUTO_SEED") != "1":
            seed_data()
        _db_initialized = True


@app.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/favicon.ico")
def favicon():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<defs><linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">'
        '<stop offset="0%" stop-color="#00e5ff"/><stop offset="100%" stop-color="#00e676"/>'
        '</linearGradient></defs>'
        '<circle cx="32" cy="32" r="30" fill="url(#g)"/>'
        '<path d="M35 12L18 36h13l-2 16 17-24H33z" fill="#04131c"/>'
        '</svg>'
    )
    return Response(svg, mimetype="image/svg+xml")


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        if not username or not email or len(password) < 4:
            flash("Please provide a valid username, email, and password (4+ chars).", "danger")
            return render_template("register.html")

        if User.query.filter((User.email == email) | (User.username == username)).first():
            flash("Username or email already exists. Try signing in.", "warning")
            return render_template("register.html")

        hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")
        user = User(username=username, email=email, password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash("Welcome to HabitFlow! Your account is ready.", "success")
        return redirect(url_for("dashboard"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user, remember=bool(request.form.get("remember")))
            flash(f"Welcome back, {user.username}!", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid email or password. Please try again.", "danger")
    return render_template("login.html")


@app.route("/demo-login", methods=["POST"])
def demo_login():
    user = User.query.filter_by(email="test@example.com").first()
    if user:
        login_user(user)
        flash("Signed in to Demo Account!", "info")
        return redirect(url_for("dashboard"))
    flash("Demo user not found.", "danger")
    return redirect(url_for("login"))


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Routes: Core Application
# ---------------------------------------------------------------------------
@app.route("/dashboard")
@login_required
def dashboard():
    stats = get_user_analytics(current_user)
    viz = get_progress_visualizations(current_user)
    return render_template("dashboard.html", stats=stats, viz=viz)


@app.route("/habits", methods=["GET", "POST"])
@login_required
def habits():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        category = request.form.get("category") or "Other"
        goal_type = request.form.get("goal_type") or "Streak"
        target_value = (request.form.get("target_value") or "Daily").strip()
        reminder_time = (request.form.get("reminder_time") or "").strip()

        if name:
            habit = Habit(
                name=name,
                category=category,
                goal_type=goal_type,
                target_value=target_value,
                reminder_time=reminder_time,
                author=current_user,
            )
            db.session.add(habit)
            db.session.commit()
            unlocked, _ = evaluate_achievements(current_user)
            flash(f'Habit "{name}" added!', "success")
            for badge_name in unlocked:
                flash(f"Achievement Unlocked: {badge_name}!", "info")
        return redirect(url_for("habits"))

    selected_category = request.args.get("category", "All")
    stats = get_user_analytics(current_user)
    habit_list = stats["habit_stats"]
    if selected_category != "All":
        habit_list = [h for h in habit_list if h["habit"].category == selected_category]

    return render_template(
        "habits.html",
        habits=habit_list,
        all_habits_count=stats["total_habits"],
        completed_today_count=stats["completed_today"],
        daily_rate=stats["daily_rate"],
        selected_category=selected_category,
    )


@app.route("/habits/<int:habit_id>/edit", methods=["POST"])
@login_required
def edit_habit(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    if habit.user_id != current_user.id:
        flash("Unauthorized action.", "danger")
        return redirect(url_for("habits"))

    name = (request.form.get("name") or "").strip()
    if name:
        habit.name = name
    habit.category = request.form.get("category") or habit.category
    habit.goal_type = request.form.get("goal_type") or habit.goal_type
    habit.target_value = (request.form.get("target_value") or habit.target_value).strip()
    habit.reminder_time = (request.form.get("reminder_time") or "").strip()
    db.session.commit()
    evaluate_achievements(current_user)
    flash(f'Updated "{habit.name}".', "success")
    return redirect(url_for("habits"))


@app.route("/habits/<int:habit_id>/delete", methods=["POST"])
@login_required
def delete_habit(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    if habit.user_id != current_user.id:
        flash("Unauthorized action.", "danger")
        return redirect(url_for("habits"))
    name = habit.name
    db.session.delete(habit)
    db.session.commit()
    flash(f'Deleted habit "{name}".', "info")
    return redirect(url_for("habits"))


@app.route("/api/habits/<int:habit_id>/toggle", methods=["POST"])
@login_required
def toggle_habit(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    if habit.user_id != current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json(silent=True) or {}
    action_date_str = data.get("date")
    action_date = (
        datetime.strptime(action_date_str, "%Y-%m-%d").date()
        if action_date_str
        else date.today()
    )

    log = HabitLog.query.filter_by(habit_id=habit.id, date=action_date).first()
    if log:
        log.completed = not log.completed
    else:
        log = HabitLog(habit_id=habit.id, date=action_date, completed=True)
        db.session.add(log)

    if log.completed:
        current_user.xp += 20
    else:
        current_user.xp = max(0, current_user.xp - 20)

    current_user.level = 1 + (current_user.xp // 100)
    db.session.commit()

    unlocked, _ = evaluate_achievements(current_user)
    habit_stat = get_habit_stats(habit)
    user_stats = get_user_analytics(current_user)
    xp_info = get_xp_progress(current_user)

    return jsonify({
        "success": True,
        "completed": log.completed,
        "date": str(action_date),
        "habit_streak": habit_stat["current_streak"],
        "completed_today": user_stats["completed_today"],
        "total_habits": user_stats["total_habits"],
        "daily_rate": user_stats["daily_rate"],
        "overall_streak": user_stats["current_streak"],
        "xp": xp_info["xp"],
        "level": xp_info["level"],
        "xp_in_level": xp_info["xp_in_level"],
        "unlocked_achievements": unlocked,
    })


@app.route("/analytics")
@login_required
def analytics():
    stats = get_user_analytics(current_user)
    viz = get_progress_visualizations(current_user)
    return render_template("analytics.html", stats=stats, viz=viz)


@app.route("/api/progress-visualizations")
@login_required
def api_progress_visualizations():
    start_str = (request.args.get("start") or "").strip()
    end_str = (request.args.get("end") or "").strip()
    habit_id_raw = (request.args.get("habit_id") or "").strip()
    category = (request.args.get("category") or "All").strip()

    start_d = None
    end_d = None
    if start_str:
        try:
            start_d = date.fromisoformat(start_str)
        except ValueError:
            start_d = None
    if end_str:
        try:
            end_d = date.fromisoformat(end_str)
        except ValueError:
            end_d = None

    habit_id = None
    if habit_id_raw and habit_id_raw != "all":
        try:
            habit_id = int(habit_id_raw)
        except ValueError:
            habit_id = None

    data = get_progress_visualizations(
        current_user,
        start_date=start_d,
        end_date=end_d,
        habit_id=habit_id,
        category=category,
    )
    return jsonify(data)


@app.route("/api/analytics")
@login_required
def api_analytics():
    stats = get_user_analytics(current_user)
    return jsonify({
        "weekly_labels": stats["weekly_labels"],
        "weekly_counts": stats["weekly_counts"],
        "weekly_rates": stats["weekly_rates"],
        "monthly_completed": stats["monthly_completed"],
        "monthly_missed": stats["monthly_missed"],
        "category_labels": stats["category_labels"],
        "category_rates": stats["category_rates"],
        "habit_labels": [h["habit"].name for h in stats["habit_stats"]],
        "habit_rates": [h["completion_rate"] for h in stats["habit_stats"]],
    })


@app.route("/journal", methods=["GET", "POST"])
@login_required
def journal():
    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        content = (request.form.get("content") or "").strip()
        mood = (request.form.get("mood") or "Good").strip()
        entry_date_raw = (request.form.get("entry_date") or "").strip()

        entry_dt = datetime.utcnow()
        if entry_date_raw:
            try:
                parsed_d = date.fromisoformat(entry_date_raw)
                entry_dt = datetime.combine(parsed_d, datetime.utcnow().time().replace(microsecond=0))
            except ValueError:
                pass

        if not title and content:
            title = f"Reflection — {entry_dt.strftime('%b %d, %Y')}"

        if title and content:
            entry = JournalEntry(title=title, content=content, mood=mood, date=entry_dt, author=current_user)
            db.session.add(entry)
            current_user.xp += 15
            current_user.level = 1 + (current_user.xp // 100)
            db.session.commit()
            unlocked, _ = evaluate_achievements(current_user)
            flash("Journal entry saved! +15 XP", "success")
            for badge_name in unlocked:
                flash(f"Achievement Unlocked: {badge_name}!", "info")
        else:
            flash("Please write your reflection before saving.", "warning")
        return redirect(url_for("journal"))

    entries = JournalEntry.query.filter_by(user_id=current_user.id).order_by(JournalEntry.date.desc()).all()
    mood_counts = {}
    for e in entries:
        mood_counts[e.mood] = mood_counts.get(e.mood, 0) + 1
    return render_template("journal.html", entries=entries, mood_counts=mood_counts, today_iso=date.today().isoformat())


@app.route("/journal/<int:entry_id>/delete", methods=["POST"])
@login_required
def delete_journal(entry_id):
    entry = JournalEntry.query.get_or_404(entry_id)
    if entry.user_id != current_user.id:
        flash("Unauthorized.", "danger")
        return redirect(url_for("journal"))
    db.session.delete(entry)
    db.session.commit()
    flash("Journal entry deleted.", "info")
    return redirect(url_for("journal"))


@app.route("/achievements")
@login_required
def achievements():
    _, metrics = evaluate_achievements(current_user)
    unlocked_records = {
        a.code: a for a in Achievement.query.filter_by(user_id=current_user.id).all()
    }
    badges = []
    for item in ACHIEVEMENT_CATALOG:
        code = item["code"]
        current_val = min(metrics.get(code, 0), item["target"])
        progress_pct = round((current_val / item["target"]) * 100)
        badges.append({
            **item,
            "unlocked": code in unlocked_records,
            "unlocked_at": unlocked_records[code].unlocked_at if code in unlocked_records else None,
            "current_val": current_val,
            "progress_pct": progress_pct,
        })
    return render_template("achievements.html", badges=badges)


@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        theme = request.form.get("theme") or "dark"
        reminder_time = request.form.get("reminder_time") or "08:30"
        reminders_enabled = bool(request.form.get("reminders_enabled"))
        quotes_enabled = bool(request.form.get("quotes_enabled"))

        if username and username != current_user.username:
            if User.query.filter(User.username == username, User.id != current_user.id).first():
                flash("Username is already taken.", "danger")
                return redirect(url_for("settings"))
            current_user.username = username

        if email and email != current_user.email:
            if User.query.filter(User.email == email, User.id != current_user.id).first():
                flash("Email is already in use.", "danger")
                return redirect(url_for("settings"))
            current_user.email = email

        current_user.theme = theme if theme in ("dark", "light") else "dark"
        current_user.reminder_time = reminder_time
        current_user.reminders_enabled = reminders_enabled
        current_user.quotes_enabled = quotes_enabled
        db.session.commit()
        flash("Settings & reminder preferences saved!", "success")
        return redirect(url_for("settings"))

    return render_template("settings.html")


@app.route("/api/theme", methods=["POST"])
@login_required
def toggle_theme():
    data = request.get_json(silent=True) or {}
    new_theme = data.get("theme")
    if new_theme not in ("dark", "light"):
        new_theme = "light" if current_user.theme == "dark" else "dark"
    current_user.theme = new_theme
    db.session.commit()
    return jsonify({"success": True, "theme": current_user.theme})


@app.route("/settings/reset", methods=["POST"])
@login_required
def reset_data():
    Habit.query.filter_by(user_id=current_user.id).delete()
    JournalEntry.query.filter_by(user_id=current_user.id).delete()
    Achievement.query.filter_by(user_id=current_user.id).delete()
    current_user.xp = 0
    current_user.level = 1
    db.session.commit()
    flash("All habits, logs, journals, and XP have been reset.", "warning")
    return redirect(url_for("dashboard"))


@app.route("/export/csv")
@login_required
def export_csv():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Habit Name", "Category", "Goal Type", "Target", "Date", "Completed"])

    habits = Habit.query.filter_by(user_id=current_user.id).all()
    for h in habits:
        if h.logs:
            for log in sorted(h.logs, key=lambda x: x.date, reverse=True):
                writer.writerow([h.name, h.category, h.goal_type, h.target_value, log.date.isoformat(), log.completed])
        else:
            writer.writerow([h.name, h.category, h.goal_type, h.target_value, "-", "No logs"])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=habitflow_logs.csv"},
    )


@app.route("/export/report")
@login_required
def export_report():
    stats = get_user_analytics(current_user)
    entries = JournalEntry.query.filter_by(user_id=current_user.id).order_by(JournalEntry.date.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["HabitFlow Summary Report", f"User: {current_user.username}", f"Generated: {date.today()}"])
    writer.writerow([])
    writer.writerow(["Level", current_user.level, "Total XP", current_user.xp])
    writer.writerow(["Current Streak", stats["current_streak"], "Longest Streak", stats["longest_streak"]])
    writer.writerow(["Weekly Consistency (%)", stats["weekly_consistency"], "Monthly Progress (%)", stats["monthly_progress"]])
    writer.writerow([])
    writer.writerow(["Habit", "Category", "Completion Rate (%)", "Current Streak", "Longest Streak", "Missed (30d)"])
    for h in stats["habit_stats"]:
        writer.writerow([
            h["habit"].name,
            h["habit"].category,
            h["completion_rate"],
            h["current_streak"],
            h["longest_streak"],
            h["missed_count"],
        ])
    writer.writerow([])
    writer.writerow(["Journal Date", "Mood", "Title", "Reflection"])
    for e in entries:
        writer.writerow([e.date.strftime("%Y-%m-%d"), e.mood, e.title, e.content])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=habitflow_full_report.csv"},
    )


# ---------------------------------------------------------------------------
# Seed Demo Data
# ---------------------------------------------------------------------------
def seed_data():
    with app.app_context():
        db.create_all()
        if User.query.count() == 0:
            hashed_pw = bcrypt.generate_password_hash("password").decode("utf-8")
            user = User(
                username="Sathwika",
                email="test@example.com",
                password=hashed_pw,
                xp=140,
                level=2,
            )
            db.session.add(user)
            db.session.commit()

            today = date.today()
            habits_spec = [
                ("Morning Workout", "Fitness", "Duration", "30 min", "07:00"),
                ("Read 20 Minutes", "Reading", "Duration", "20 min", "21:00"),
                ("Deep Meditation", "Meditation", "Streak", "10 min", "07:30"),
                ("Algorithm Practice", "Coding", "Quantity", "2 problems", "18:00"),
                ("Hydrate 2.5L", "Water Intake", "Quantity", "2.5 L", "12:00"),
            ]
            created_habits = []
            for name, cat, gtype, target, rtime in habits_spec:
                h = Habit(
                    name=name,
                    category=cat,
                    goal_type=gtype,
                    target_value=target,
                    reminder_time=rtime,
                    created_at=datetime.utcnow() - timedelta(days=25),
                    user_id=user.id,
                )
                db.session.add(h)
                created_habits.append(h)
            db.session.commit()

            # Seed realistic 21-day completion logs with a strong active streak
            patterns = [
                lambda i: i != 5 and i != 12 and i != 18,
                lambda i: i != 3 and i != 9 and i != 16,
                lambda i: i % 4 != 3,
                lambda i: i % 3 != 2,
                lambda i: i != 4 and i != 11,
            ]
            for h_idx, habit in enumerate(created_habits):
                for day_offset in range(21):
                    d = today - timedelta(days=day_offset)
                    completed = True if day_offset < 3 and h_idx < 4 else patterns[h_idx](day_offset)
                    if day_offset == 0 and h_idx == 4:
                        completed = False  # leave 1 incomplete today so user can click & test toggle!
                    db.session.add(HabitLog(habit_id=habit.id, date=d, completed=completed))

            journals = [
                ("High-energy morning routine", "Completed my workout and meditation before 8 AM. Focus stayed sharp all day.", "Great", 0),
                ("Steady deep work session", "Solved two dynamic programming challenges and read 25 pages before bed.", "Good", 1),
                ("Mid-week recharge", "Felt slightly fatigued in the afternoon, took a short walk and hydrated well.", "Okay", 3),
            ]
            for title, content, mood, offset in journals:
                db.session.add(
                    JournalEntry(
                        title=title,
                        content=content,
                        mood=mood,
                        date=datetime.utcnow() - timedelta(days=offset),
                        user_id=user.id,
                    )
                )
            db.session.commit()
            evaluate_achievements(user)


if os.environ.get("HABITFLOW_SKIP_AUTO_SEED") != "1":
    seed_data()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(debug=os.environ.get("FLASK_DEBUG", "1") == "1", host="127.0.0.1", port=port, use_reloader=False)
