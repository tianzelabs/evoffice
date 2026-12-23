# Chapter 2 · Experiment record

[English story](en.md) · [中文正文](zh.md) · [中文复现](REPRODUCE.zh.md)

## Protocol and baseline

Can a two-weight perceptron improve on a fixed set of examples excluded from training when it can update after mistakes? The protocol predicts an advantage of at least 25 percentage points over a frozen perceptron on four fixed holdout inputs. Start both at zero. Train on `(-1,-1)`, `(+1,-1)`, `(-1,+1)` and `(+1,+1)` once in that order. The label is the sign of the first coordinate. A zero score predicts +1. On a mistake the enabled model adds the input scaled by the label to its weights and adds the label to its bias. The frozen control receives the same sequence and suppresses these changes. The original holdout doubles each input coordinate.

The separate [directional diagnostic](DIAGNOSTIC.md) uses eight previously unused directions near the hypothesized boundary. It retains both saved models and allows zero extra fitting.

## Reproduce and replay

From the repository root, use Python 3.9 or later and its standard-library SQLite module.

```sh
out=$(mktemp -d)
python3 002-the-negative-side/code/reproduce.py "$out/perceptron"
```

The command creates a new database, runs the training entry point twice, applies the diagnostic, and exports rows and a self-contained HTML file. Open `$out/perceptron/replay.zh.html` in a browser. The [archived HTML](artifacts/replay.zh.html) works once downloaded and opened locally. The replay shows the weights, decision boundary, predictions and queryable training event at the selected step. The maintained [product branch](https://github.com/tianzelabs/skit/tree/product) generates an English replay.

## Observations

| Evaluation | Updates enabled | Frozen | Gap |
| --- | ---: | ---: | ---: |
| Fixed holdout | 4/4 | 2/4 | +50 percentage points |
| Directional diagnostic | 8/8 | 4/8 | +50 percentage points |

The frozen run misses all four negative diagnostic points. The fitted weights `(2, 0)` and zero bias implement the fixture's sign rule away from zero. The [run summary](artifacts/run.txt) records eight persisted events and zero new events on the repeat. The [SQL export](artifacts/rows.json) contains the fixtures, eight training events, sixteen connection events, weights and raw predictions. These selected points leave performance at the exact boundary and generalization to other tasks open.
