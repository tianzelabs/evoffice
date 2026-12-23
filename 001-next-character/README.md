# Chapter 1 · Experiment record

[English story](en.md) · [中文正文](zh.md) · [中文复现](REPRODUCE.zh.md)

The bells and the choice on the blackboard belong to the story. The experiment asks whether SQLite reproduces a fixed causal forward pass and preserves the audit for one output-only SGD step. The training sample supplies the target for that same update.

## Protocol and reference

The fixture places inputs `A B A` at positions 0–2 and uses `B A B` as next-token targets. A second sequence changes the last input from A to B while retaining the same weights and positions. Token embeddings are one-hot, absolute position offsets are fixed, Q and K are identity projections, and V and the initial readout are fixed two-by-two matrices. All values are in [schema.sql](code/schema.sql).

The [runner](code/run.py) compares Q/K/V, causal edge weights, context, logits, and probabilities against independent Python vector loops within absolute tolerance 1e-12. Eligible edges satisfy `j <= i`, and the weights for each query sum to one. Changing the final input must leave both earlier contexts and logits unchanged within tolerance and move at least one final logit by more than 1e-3. [The step](code/step.sql) fixes all earlier parameters and updates only the output matrix at zero-based position 1, target A, with learning rate 0.1. Gradients, weights and losses must agree with the reference, training loss must fall, and reopening the file read-only must preserve the step and four per-weight records.

## Reproduce

From the repository root, use Python 3.9 or later and a SQLite build with `sqrt`, `exp` and `ln` enabled. The output directory must be new.

```sh
out=$(mktemp -d)
python3 001-next-character/code/reproduce.py "$out/attention"
sqlite3 -header -column "$out/attention/attention.sqlite" 'SELECT * FROM training_step; SELECT * FROM output_update ORDER BY dim, symbol;'
```

The optional second command uses the SQLite CLI. Read the [recorded run summary](artifacts/run.txt) and the [ordered SQL rows](artifacts/rows.json). The export reconstructs the pre-step database from the same fixture schema and reads the post-step rows from the verified saved file. Last-digit floating-point results can vary across SQLite builds within tolerance.

## Observations

The published run recorded 12 causal edges, zero forward error, zero prefix changes and a final logit change of 0.535910196696. The sample loss fell from 0.689529264341 to 0.658303696267. The verified step remained readable after reopen. This fixture leaves generalization, complete transformer blocks, full backpropagation, and performance open.
