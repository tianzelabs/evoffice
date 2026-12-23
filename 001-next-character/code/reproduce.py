"""Run the attention fixture and export the complete ordered observations."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys


SOURCE = Path(__file__).resolve().parent
QUERIES = {
    "token": "seq, pos",
    "embedding": "symbol, dim",
    "position_embedding": "pos, dim",
    "projection": "kind, src, dst",
    "input_activation": "seq, pos, dim",
    "qkv": "seq, pos, kind, dim",
    "attention": "seq, i, j",
    "context": "seq, pos, dim",
    "readout": "seq, pos, symbol",
    "next_token_loss": "seq, pos",
    "output_weight": "dim, symbol",
}
AUDIT = {"training_step": "step", "output_update": "step, dim, symbol"}


def read_rows(db, queries):
    db.row_factory = sqlite3.Row
    return {name: [dict(row) for row in db.execute(f"SELECT * FROM {name} ORDER BY {keys}")]
            for name, keys in queries.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new directory for the run")
    args = parser.parse_args()
    args.directory.mkdir()
    database = args.directory / "attention.sqlite"
    result = subprocess.run([sys.executable, SOURCE / "run.py", database], check=True,
                            stdout=subprocess.PIPE, text=True)
    (args.directory / "run.txt").write_text(result.stdout, encoding="utf-8")
    print(result.stdout, end="")
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript((SOURCE / "schema.sql").read_text(encoding="utf-8"))
        before = read_rows(db, QUERIES)
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        after = read_rows(db, {**QUERIES, **AUDIT})
    data = {"before": before, "after": after}
    (args.directory / "rows.json").write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
