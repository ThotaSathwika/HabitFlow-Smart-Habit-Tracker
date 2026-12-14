import os
import tempfile
import unittest

os.environ["HABITFLOW_SKIP_AUTO_SEED"] = "1"

import app as habitflow_app  # noqa: E402


class HabitFlowTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        habitflow_app.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI=f"sqlite:///{self.db_path}",
        )
        self.client = habitflow_app.app.test_client()
        with habitflow_app.app.app_context():
            habitflow_app.db.drop_all()
            habitflow_app.db.create_all()

    def tearDown(self):
        with habitflow_app.app.app_context():
            habitflow_app.db.session.remove()
            habitflow_app.db.drop_all()
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def register_and_login(self):
        res = self.client.post(
            "/register",
            data={
                "username": "alice",
                "email": "alice@example.com",
                "password": "secret",
            },
            follow_redirects=True,
        )
        self.assertEqual(res.status_code, 200)
        return res

    def test_auth_flow(self):
        self.register_and_login()
        logout_res = self.client.get("/logout", follow_redirects=True)
        self.assertEqual(logout_res.status_code, 200)
        self.assertIn(b"Sign in to your control center", logout_res.data)

        login_res = self.client.post(
            "/login",
            data={"email": "alice@example.com", "password": "secret"},
            follow_redirects=True,
        )
        self.assertEqual(login_res.status_code, 200)
        self.assertIn(b"DAILY FLOW", login_res.data)

    def test_habit_crud_toggle_and_gamification(self):
        self.register_and_login()
        res = self.client.post(
            "/habits",
            data={
                "name": "Morning Run",
                "category": "Fitness",
                "goal_type": "Duration",
                "target_value": "30 min",
            },
            follow_redirects=True,
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Morning Run", res.data)

        with habitflow_app.app.app_context():
            habit = habitflow_app.Habit.query.filter_by(name="Morning Run").first()
            self.assertIsNotNone(habit)
            habit_id = habit.id

        toggle_res = self.client.post(f"/api/habits/{habit_id}/toggle", json={})
        self.assertEqual(toggle_res.status_code, 200)
        payload = toggle_res.get_json()
        self.assertTrue(payload["success"])
        self.assertTrue(payload["completed"])
        self.assertGreaterEqual(payload["xp"], 20)

        edit_res = self.client.post(
            f"/habits/{habit_id}/edit",
            data={
                "name": "Evening Run",
                "category": "Fitness",
                "goal_type": "Duration",
                "target_value": "45 min",
            },
            follow_redirects=True,
        )
        self.assertEqual(edit_res.status_code, 200)
        self.assertIn(b"Evening Run", edit_res.data)

        del_res = self.client.post(f"/habits/{habit_id}/delete", follow_redirects=True)
        self.assertEqual(del_res.status_code, 200)
        self.assertIn(b"Deleted habit", del_res.data)
        with habitflow_app.app.app_context():
            self.assertIsNone(habitflow_app.db.session.get(habitflow_app.Habit, habit_id))

    def test_journal_analytics_exports_and_settings(self):
        self.register_and_login()
        self.client.post(
            "/habits",
            data={
                "name": "Deep Reading",
                "category": "Reading",
                "goal_type": "Duration",
                "target_value": "20 min",
            },
            follow_redirects=True,
        )
        j_res = self.client.post(
            "/journal",
            data={
                "title": "Day 1",
                "content": "Focused and energized.",
                "mood": "Great",
                "entry_date": "2026-05-14",
            },
            follow_redirects=True,
        )
        self.assertEqual(j_res.status_code, 200)
        self.assertIn(b"Day 1", j_res.data)
        self.assertIn(b"May 14, 2026", j_res.data)

        for route in [
            "/dashboard",
            "/analytics",
            "/achievements",
            "/settings",
            "/api/analytics",
            "/api/progress-visualizations",
            "/api/progress-visualizations?category=Reading",
        ]:
            r = self.client.get(route)
            self.assertEqual(r.status_code, 200, f"Failed route: {route}")

        viz_data = self.client.get("/api/progress-visualizations?category=Reading").get_json()
        self.assertEqual(viz_data["kpis"]["active_habits"], 1)
        self.assertEqual(len(viz_data["habit_series"]), 1)
        self.assertEqual(viz_data["habit_series"][0]["name"], "Deep Reading")

        ach_res = self.client.get("/achievements")
        self.assertEqual(ach_res.status_code, 200)
        self.assertIn(b"Reflective Mind", ach_res.data)
        self.assertIn(b"Habit Architect", ach_res.data)

        csv_res = self.client.get("/export/csv")
        self.assertEqual(csv_res.status_code, 200)
        self.assertIn("text/csv", csv_res.content_type)

        report_res = self.client.get("/export/report")
        self.assertEqual(report_res.status_code, 200)
        self.assertIn(b"HabitFlow Summary Report", report_res.data)

        theme_res = self.client.post("/api/theme", json={"theme": "light"})
        self.assertEqual(theme_res.status_code, 200)
        self.assertEqual(theme_res.get_json()["theme"], "light")


if __name__ == "__main__":
    unittest.main()
