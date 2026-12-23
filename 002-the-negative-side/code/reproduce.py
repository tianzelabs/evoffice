"""Train the perceptron and export its ordered rows and offline replay."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys


SOURCE = Path(__file__).resolve().parent
QUERIES = {
    "example": "id",
    "feature": "name",
    "example_feature": "example_id, feature_name",
    "neuron": "id",
    "connection": "neuron_id, feature_name",
    "training_event": "neuron_id, example_id",
    "connection_event": "neuron_id, example_id, feature_name",
    "prediction": "neuron_id, example_id",
    "diagnostic_example": "id",
    "diagnostic_prediction": "neuron_id, example_id",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new directory for the run")
    args = parser.parse_args()
    args.directory.mkdir()
    database = args.directory / "perceptron.sqlite"
    runs = [
        subprocess.run([sys.executable, SOURCE / "run.py", database], check=True,
                       stdout=subprocess.PIPE, text=True).stdout
        for _ in range(2)
    ]
    text = "First run\n" + runs[0] + "\nReopen and repeat\n" + runs[1]
    (args.directory / "run.txt").write_text(text, encoding="utf-8")
    print(text, end="")
    with closing(sqlite3.connect(database)) as db:
        db.executescript((SOURCE / "diagnostic.sql").read_text(encoding="utf-8"))
        db.row_factory = sqlite3.Row
        rows = {name: [dict(row) for row in db.execute(f"SELECT * FROM {name} ORDER BY {keys}")]
                for name, keys in QUERIES.items()}
    (args.directory / "rows.json").write_text(
        json.dumps(rows, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    subprocess.run([sys.executable, SOURCE / "report.py", database, args.directory / "replay.zh.html"],
                   check=True)


if __name__ == "__main__":
    main()
