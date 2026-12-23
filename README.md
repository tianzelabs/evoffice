# SKIT · Inspectable learning and causal attention in SQLite

## Abstract

SKIT is a pair of executable SQLite experiments on synthetic fixtures. A perceptron records every presentation and weight change and compares its error-driven update with a frozen control. A single causal attention head compares intermediate SQL rows against an independent Python calculation and records one output-only update. The database serves as a computational substrate and an inspectable ledger.

## Methods

- **Perceptron.** A two-feature neuron sees four labeled points in a fixed order. The enabled and frozen conditions start with identical zero weights and bias. They differ in whether a prediction error changes the model. The fixed holdout consists of four scaled versions of the training points. Eight further points vary direction and distance to the decision boundary. The original prediction was an improvement of at least 25 percentage points on the fixed holdout. See the [perceptron protocol](experiments/sql-perceptron/README.md) and [directional diagnostic](experiments/sql-perceptron/DIAGNOSTIC.md).
- **Attention.** Fixed two-dimensional embeddings feed single-head causal attention over two three-token inputs. The second input changes only the final token. The runner compares SQL with independent Python loops, perturbs the final token, and verifies one output-layer SGD step and its durable trace. See the [attention protocol](experiments/sql-attention/README.md).

## Results

| Check | Observation |
| --- | --- |
| Perceptron holdout | Enabled 4/4, frozen 2/4 |
| Directional diagnostic | Enabled 8/8, frozen 4/8 |
| Attention forward pass | 12 legal edges across two sequences, maximum error 0 on the recorded run |
| Future-token perturbation | Prefix maximum change 0, final-position maximum logit change 0.535910196696 |
| Output-only update | Training-sample loss 0.689529264341 → 0.658303696267, with one step and four per-weight records readable after reopen |

The chapter archives contain the [attention rows](https://github.com/tianzelabs/skit/tree/main/001-next-character/artifacts) and the [perceptron rows and interactive replay](https://github.com/tianzelabs/skit/tree/main/002-the-negative-side/artifacts).

## Limitations

The perceptron evaluation uses deterministic, hand-selected points and one pass. The attention loss is measured on the sample used for the update. The attention prototype uses frozen embeddings and Q/K/V projections and omits residuals, LayerNorm, MLPs, multiple heads, and backpropagation through attention. These experiments leave generalization, training at scale, and relational performance trade-offs open.

## Reproduction

Use Python 3.9 or later with the standard-library SQLite module. The attention experiment requires SQLite's built-in math functions. Use new paths for fresh runs.

```sh
python3 -m unittest discover -s tests -v
out=$(mktemp -d)
python3 experiments/sql-attention/run.py "$out/attention.sqlite"
python3 experiments/sql-perceptron/run.py "$out/perceptron.sqlite"
python3 experiments/sql-perceptron/report.py "$out/perceptron.sqlite" "$out/index.html"
```

Open `index.html` in a browser to scrub through training, switch conditions and evaluation sets, and inspect SQL trace rows. The [deployment guide](DEPLOY.md) covers offline use and static hosting. The [main branch](https://github.com/tianzelabs/skit/tree/main) contains the bilingual novel and fixed experiment snapshots.
