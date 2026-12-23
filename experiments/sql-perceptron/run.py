"""Initialize the SQLite fixture, train once, and read the saved model back."""

import argparse
from contextlib import closing
from pathlib import Path
import sqlite3


APPLICATION_ID = 0x534B4954
SCHEMA_VERSION = 1


def initialize(db):
    application_id = db.execute("PRAGMA application_id").fetchone()[0]
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if (application_id, version) == (APPLICATION_ID, SCHEMA_VERSION):
        return
    if application_id or version or db.execute("SELECT 1 FROM sqlite_master").fetchone():
        raise ValueError("use a new database or an existing SQL perceptron database")
    db.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))


def train_once(db):
    # Take the write lock before reading which events have already been applied.
    with db:
        db.execute("BEGIN IMMEDIATE")
        pending = db.execute("""
            SELECT n.id, e.id FROM example AS e CROSS JOIN neuron AS n
            WHERE e.split = 'train' AND NOT EXISTS (
                SELECT 1 FROM training_event AS t
                WHERE t.example_id = e.id AND t.neuron_id = n.id
            )
            ORDER BY e.position, n.id
        """).fetchall()
        for neuron_id, example_id in pending:
            event = db.execute("""
                INSERT INTO training_event
                SELECT n.id, e.id, p.score, p.label, n.bias,
                       CASE WHEN n.updates_enabled AND p.label <> e.label
                            THEN e.label ELSE 0 END
                FROM prediction AS p
                JOIN example AS e ON e.id = p.example_id
                JOIN neuron AS n ON n.id = p.neuron_id
                WHERE n.id = ? AND e.id = ? AND e.split = 'train'
            """, (neuron_id, example_id))
            if event.rowcount != 1:
                raise ValueError("missing prediction for a training example")
    return len(pending)


def report(db):
    for row in db.execute("""
        SELECT p.neuron_id, e.position, e.label, p.label, p.score
        FROM prediction AS p JOIN example AS e ON e.id = p.example_id
        WHERE e.split = 'holdout'
        ORDER BY p.neuron_id, e.position
    """):
        neuron_id, position, label, predicted, score = row
        print(f"{neuron_id} holdout {position}: label={label} prediction={predicted} score={score}")

    counts = db.execute("""
        SELECT p.neuron_id, SUM(p.label = e.label), COUNT(*)
        FROM prediction AS p JOIN example AS e ON e.id = p.example_id
        WHERE e.split = 'holdout'
        GROUP BY p.neuron_id
        ORDER BY p.neuron_id
    """).fetchall()
    accuracies = {}
    for neuron_id, correct, total in counts:
        accuracies[neuron_id] = 100 * correct / total
        print(f"{neuron_id}: {correct}/{total} correct")
    gap = accuracies["enabled"] - accuracies["frozen"]
    print(f"Enabled minus frozen: {gap:+g} percentage points")
    print(f"Saved training events: {db.execute('SELECT COUNT(*) FROM training_event').fetchone()[0]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="path to a file-backed SQLite database")
    args = parser.parse_args()
    try:
        with closing(sqlite3.connect(args.database.resolve())) as db:
            db.execute("PRAGMA foreign_keys = ON")
            initialize(db)
            inserted = train_once(db)
        print(f"New training events: {inserted}")
        with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            report(db)
    except (sqlite3.Error, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
