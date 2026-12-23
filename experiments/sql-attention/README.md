# Single-head causal attention and an output update

The fixed input is `A B A` with targets `B A B`. The perturbation changes the last input token to `B`. The embedding vectors are (1, 0) and (0, 1). The position vectors are (0, 0), (0.25, −0.25) and (−0.25, 0.25). Q and K are identity projections, V has rows (1, 0.5) and (−0.5, 1), and the initial readout has rows (0.5, −0.5) and (−0.25, 0.25).

The [schema](schema.sql) defines Q/K/V, causal attention, context, readout and next-token loss as views. Attention joins only keys from the same sequence at positions no later than the query, then normalizes shifted exponentials. The independent Python reference checks matching rows to absolute tolerance 1e-12 and requires each attention row to sum to one. The perturbation must preserve prefix context and logits within tolerance while changing a final-position logit by more than 1e-3.

[One transaction](step.sql) trains only the readout using the base sequence at zero-based position 1, target A, and learning rate 0.1. The runner requires loss to decrease at that position, checks every weight and gradient against the reference, then checks the records again on a read-only connection.

```sh
out=$(mktemp -d)
python3 experiments/sql-attention/run.py "$out/attention.sqlite"
sqlite3 -header -column "$out/attention.sqlite" 'SELECT * FROM training_step; SELECT * FROM output_update ORDER BY dim, symbol;'
```

Use a new database path. The optional inspection command requires the SQLite CLI. The runner uses Python's SQLite module with `sqrt`, `exp` and `ln` enabled. The recorded fixture yielded 12 causal edges, zero prefix change and a final logit change of 0.535910196696. The one training-sample loss fell from 0.689529264341 to 0.658303696267. The [chapter snapshot](https://github.com/tianzelabs/skit/tree/main/001-next-character) records the inputs, intermediate rows and audit rows.
