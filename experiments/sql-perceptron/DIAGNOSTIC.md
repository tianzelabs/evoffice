# Directional diagnostic

## Plan recorded before running the diagnostic

Does the fitted EXP001 neuron retain its advantage when held-out inputs change direction and move closer to the hypothesized boundary `x1 = 0`? Leave the original training pass and four holdout rows intact. Use a separate diagnostic set consisting of all eight combinations from these two blocks:

| First coordinate | Second coordinate |
| --- | --- |
| −0.125, +0.125 | −2, +2 |
| −0.5, +0.5 | −1.5, +1.5 |

Label by the sign of the first coordinate, as in EXP001. Compare the original update-enabled and frozen neurons without further fitting. Report correct out of eight, the enabled-minus-frozen accuracy gap in percentage points, and any misclassified points. Report the original holdout separately. Both blocks deliberately vary the nuisance coordinate and use directions absent from training.

This deterministic, balanced challenge probes a narrow hypothesis about the supplied rule and two bands near its boundary. It uses no random sample or independent population estimate. Skip a training change if the enabled model reaches the ceiling. If errors expose a coverage or order issue, specify one change and lock a separate confirmatory fixture before any new fitting. The diagnostic fixture would remain exploratory.

## Observed results

| Evaluation set | Updates enabled | Frozen | Accuracy gap |
| --- | ---: | ---: | ---: |
| Original holdout | 4/4 | 2/4 | +50 percentage points |
| Directional diagnostic | 8/8 | 4/8 | +50 percentage points |

The frozen neuron predicted +1 for all eight diagnostic points and missed IDs 1, 3, 5 and 7, the four negatives. The fitted neuron missed none. Its saved weights `(2, 0)` and bias `0` implement the sign rule away from zero. The gain on these points extends beyond rescaling the training vectors. The diagnostic still uses a deterministic rule chosen for the fixture and does not probe points exactly on the boundary.

The fitted neuron reached the predefined ceiling. We skipped further fitting and did not create or evaluate a confirmatory set. The diagnostic points and predictions are queryable in `diagnostic_example` and `diagnostic_prediction`.
