import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing


EXPERIMENTS = Path(__file__).resolve().parents[1] / "experiments"


def run(experiment, script, *paths):
    result = subprocess.run(
        [sys.executable, EXPERIMENTS / experiment / script, *paths],
        check=True, capture_output=True, text=True,
    )
    return result.stdout


class Experiments(unittest.TestCase):
    def test_attention_causal_edges_and_atomic_audit(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "attention.sqlite"
            run("sql-attention", "run.py", database)
            step = (EXPERIMENTS / "sql-attention" / "step.sql").read_text()
            with closing(sqlite3.connect(database)) as db:
                db.execute("PRAGMA foreign_keys = ON")
                self.assertEqual(db.execute("SELECT COUNT(*) FROM attention").fetchone(), (12,))
                self.assertEqual(db.execute("SELECT COUNT(*) FROM attention WHERE j > i").fetchone(), (0,))
                saved = list(db.iterdump())
                with self.assertRaises(sqlite3.IntegrityError):
                    db.executescript(step)
                db.rollback()
                self.assertEqual(list(db.iterdump()), saved)
                db.execute("DELETE FROM output_update")
                db.execute("DELETE FROM training_step")
                db.execute("UPDATE output_weight SET weight = -weight")
                db.execute("""
                    CREATE TEMP TRIGGER fail_write BEFORE UPDATE ON output_weight
                    BEGIN SELECT RAISE(ABORT, 'injected update failure'); END
                """)
                db.commit()
                before_failure = list(db.iterdump())
                with self.assertRaisesRegex(sqlite3.IntegrityError, "injected update failure"):
                    db.executescript(step)
                db.rollback()
                self.assertEqual(list(db.iterdump()), before_failure)
                self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_perceptron_replay_uses_saved_events_and_diagnostic(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "perceptron.sqlite"
            report = Path(directory) / "index.html"
            first = run("sql-perceptron", "run.py", database)
            repeat = run("sql-perceptron", "run.py", database)
            self.assertIn("New training events: 8", first)
            self.assertIn("New training events: 0", repeat)
            before_report = database.read_bytes()
            run("sql-perceptron", "report.py", database, report)
            self.assertEqual(before_report, database.read_bytes())
            with closing(sqlite3.connect(database)) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM connection_event").fetchone(), (16,))
            html = report.read_text(encoding="utf-8")
            self.assertIn('<html lang="en">', html)
            payload = re.search(r'id="report-data">(.*?)</script>', html).group(1)
            rows = json.loads(payload)
            self.assertEqual(len(rows["events"]), 8)
            self.assertEqual(
                [len(row["connections"]) for row in rows["events"]], [2] * 8
            )
            for group, condition, correct, total in (
                ("holdout", "enabled", 4, 4), ("holdout", "frozen", 2, 4),
                ("diagnostic", "enabled", 8, 8), ("diagnostic", "frozen", 4, 8),
            ):
                predictions = [row for row in rows["predictions"]
                               if (row["split"], row["neuron_id"]) == (group, condition)]
                self.assertEqual(len(predictions), total)
                self.assertEqual(sum(r["label"] == r["prediction"] for r in predictions), correct)


if __name__ == "__main__":
    unittest.main()
