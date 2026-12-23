"""Export an offline replay from a completed SQLite perceptron run."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3


def load_report(db):
    def rows(sql):
        return [dict(row) for row in db.execute(sql)]

    points = rows("""
        SELECT e.id, e.split, e.position, e.label, x.value AS x1, y.value AS x2
        FROM example AS e
        JOIN example_feature AS x ON x.example_id = e.id AND x.feature_name = 'x1'
        JOIN example_feature AS y ON y.example_id = e.id AND y.feature_name = 'x2'
        UNION ALL
        SELECT id, 'diagnostic', id, label, x1, x2 FROM diagnostic_example
        ORDER BY split, position
    """)
    events = rows("""
        SELECT t.*, e.position, e.label
        FROM training_event AS t JOIN example AS e ON e.id = t.example_id
        ORDER BY t.neuron_id, e.position
    """)
    weights = rows("SELECT * FROM connection_event ORDER BY feature_name")
    if not events or len(events) != 2 * sum(p["split"] == "train" for p in points):
        raise ValueError("the report requires a complete training pass for both conditions")
    for event in events:
        event["connections"] = [
            row for row in weights if
            (row["neuron_id"], row["example_id"]) == (event["neuron_id"], event["example_id"])
        ]
    predictions = rows("""
        SELECT p.neuron_id, 'holdout' AS split, e.id, e.label, p.label AS prediction, p.score
        FROM prediction AS p JOIN example AS e ON e.id = p.example_id
        WHERE e.split = 'holdout'
        UNION ALL
        SELECT p.neuron_id, 'diagnostic', e.id, e.label, p.prediction, p.score
        FROM diagnostic_prediction AS p JOIN diagnostic_example AS e ON e.id = p.example_id
        ORDER BY split, neuron_id, id
    """)
    return {"points": points, "events": events, "predictions": predictions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.database.resolve() == args.output.resolve():
        parser.error("output must be separate from the SQLite database")
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        with closing(sqlite3.connect(":memory:")) as replay:
            db.backup(replay)
            replay.row_factory = sqlite3.Row
            diagnostic = Path(__file__).with_name("diagnostic.sql")
            replay.executescript(diagnostic.read_text(encoding="utf-8"))
            payload = json.dumps(load_report(replay)).replace("<", "\\u003c")
    template = Path(__file__).with_name("report.html").read_text(encoding="utf-8")
    args.output.write_text(template.replace("REPORT_PAYLOAD", payload), encoding="utf-8")


if __name__ == "__main__":
    main()
