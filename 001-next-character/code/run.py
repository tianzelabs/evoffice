"""Verify the SQLite attention and output update against independent vectors."""

import argparse
from contextlib import closing
import math
from pathlib import Path
import sqlite3


TOLERANCE = 1e-12


def softmax(values):
    peak = max(values)
    shifted = [math.exp(value - peak) for value in values]
    return [value / sum(shifted) for value in shifted]


def readout(context, head):
    return [sum(x * row[col] for x, row in zip(context, head)) for col in range(2)]


def reference(head):
    projected, attention, context, logits, probabilities = {}, {}, {}, {}, {}
    for seq, tokens in (("base", "ABA"), ("changed", "ABB")):
        x = [
            (float(token == "A") + offset, float(token == "B") - offset)
            for token, offset in zip(tokens, (0, 0.25, -0.25))
        ]
        values = [(a - 0.5 * b, 0.5 * a + b) for a, b in x]
        for i, query in enumerate(x):
            for kind, vector in (("Q", query), ("K", x[i]), ("V", values[i])):
                for dim, value in enumerate(vector):
                    projected[seq, i, kind, dim] = value
            scores = [sum(a * b for a, b in zip(query, key)) / math.sqrt(2) for key in x[:i + 1]]
            weights = softmax(scores)
            for j, weight in enumerate(weights):
                attention[seq, i, j] = weight
            hidden = [sum(w * value[dim] for w, value in zip(weights, values)) for dim in range(2)]
            for dim, value in enumerate(hidden):
                context[seq, i, dim] = value
            scores = readout(hidden, head)
            for token, logit, probability in zip("AB", scores, softmax(scores)):
                logits[seq, i, token] = logit
                probabilities[seq, i, token] = probability
    return projected, attention, context, logits, probabilities


def indexed(db, sql):
    return {tuple(row[:-1]): row[-1] for row in db.execute(sql)}


def error(actual, expected):
    if actual.keys() != expected.keys():
        raise ValueError(f"mismatched row keys: {actual.keys() ^ expected.keys()}")
    delta = max(abs(actual[key] - expected[key]) for key in actual)
    if not math.isfinite(delta) or delta > TOLERANCE:
        raise ValueError(f"numeric error {delta:g} exceeds {TOLERANCE:g}")
    return delta


def verify_forward(db, head):
    statements = (
        "SELECT seq,pos,kind,dim,value FROM qkv",
        "SELECT seq,i,j,weight FROM attention",
        "SELECT seq,pos,dim,value FROM context",
        "SELECT seq,pos,symbol,logit FROM readout",
        "SELECT seq,pos,symbol,probability FROM readout",
    )
    rows = [indexed(db, sql) for sql in statements]
    errors = [error(actual, expected) for actual, expected in zip(rows, reference(head))]
    sums = indexed(db, "SELECT seq,i,SUM(weight) FROM attention GROUP BY seq,i")
    error(sums, {key: 1 for key in sums})
    context, logits = rows[2:4]
    prefix_delta = max(
        abs(table["base", pos, dim] - table["changed", pos, dim])
        for table, dims in ((context, range(2)), (logits, "AB"))
        for pos in (0, 1) for dim in dims
    )
    suffix_delta = max(abs(logits["base", 2, t] - logits["changed", 2, t]) for t in "AB")
    if prefix_delta > TOLERANCE or suffix_delta <= 1e-3:
        raise ValueError(f"causal check failed: prefix={prefix_delta:g}, suffix={suffix_delta:g}")
    return len(rows[1]), max(errors), prefix_delta, suffix_delta


def verify_step(db, initial, updated, gradients, loss_before, loss_after):
    events = db.execute("SELECT * FROM training_step").fetchall()
    if len(events) != 1 or events[0][:5] != (1, "base", 1, "A", 0.1):
        raise ValueError("unexpected training metadata")
    deltas = [error({("before",): events[0][5]}, {("before",): loss_before})]
    for column, matrix in (("before", initial), ("gradient", gradients), ("after", updated), ("weight", updated)):
        table = "output_weight" if column == "weight" else "output_update"
        actual = indexed(db, f"SELECT dim,symbol,{column} FROM {table}")
        expected = {(dim, token): matrix[dim][col] for dim in range(2) for col, token in enumerate("AB")}
        deltas.append(error(actual, expected))
    after = db.execute("SELECT loss FROM next_token_loss WHERE seq='base' AND pos=1").fetchone()[0]
    deltas.append(error({("after",): after}, {("after",): loss_after}))
    if after >= events[0][5]:
        raise ValueError("sample loss did not decrease")
    return max(deltas)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="new SQLite file")
    args = parser.parse_args()
    initial = ((0.5, -0.5), (-0.25, 0.25))
    context = reference(initial)[2]
    hidden = [context["base", 1, dim] for dim in range(2)]
    probabilities = softmax(readout(hidden, initial))
    gradients = [[value * (probabilities[0] - 1), value * probabilities[1]] for value in hidden]
    updated = [[w - 0.1 * g for w, g in zip(row, grad)] for row, grad in zip(initial, gradients)]
    loss_before = -math.log(probabilities[0])
    loss_after = -math.log(softmax(readout(hidden, updated))[0])

    args.database.touch(exist_ok=False)
    source = Path(__file__).parent
    with closing(sqlite3.connect(args.database)) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript((source / "schema.sql").read_text())
        edges, forward_error, prefix, suffix = verify_forward(db, initial)
        db.executescript((source / "step.sql").read_text())
        step_error = verify_step(db, initial, updated, gradients, loss_before, loss_after)
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        reopened_error = verify_step(db, initial, updated, gradients, loss_before, loss_after)
        if db.execute("PRAGMA foreign_key_check").fetchall():
            raise ValueError("broken trace foreign key")
    print(f"SQLite {sqlite3.sqlite_version}: {edges} visible edges; forward max error {forward_error:.3g}")
    print(f"Changed future token: prefix max delta {prefix:.12g}; final logit max delta {suffix:.12g}")
    print(f"Output-only SGD: loss {loss_before:.12f} -> {loss_after:.12f}")
    print(f"Step max error {step_error:.3g}; read-only reopen max error {reopened_error:.3g}; 1 step and 4 weight rows")


if __name__ == "__main__":
    main()
