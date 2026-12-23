# Telebirr registration forecasts

Bass had the smallest mean absolute error (MAE) at the predefined 69.93 million
ceiling. Its two primary forecasts were high by 0.886 and 0.382 million.
Two dates provide a limited forecast check. They cannot establish general
accuracy or identify causal effects of social and external influence.

## Central scenario using published thresholds

Counts and errors are in millions. Rates p and q are per month.

| Model | p | q | Train MAE | Train RMSE | Train R² | Test MAE | Test RMSE | Test MAPE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bass | 0.013854 | 0.036154 | 0.528 | 0.623 | 0.9977 | 0.634 | 0.682 | 1.13% |
| Logistic | 0 | 0.087140 | 3.013 | 3.501 | 0.9269 | 5.926 | 5.930 | 10.47% |
| External only | 0.025842 | 0 | 2.089 | 2.283 | 0.9689 | 3.804 | 3.846 | 6.68% |

| Period end | Reported | Bass | Logistic | External only |
|---|---:|---:|---:|---:|
| June 2025 | 54.84 | 55.726 | 60.974 | 51.605 |
| December 2025 | 58.61 | 58.992 | 64.328 | 54.237 |

June is the cleaner check. December's reported additions exceed the change
in totals. Net growth may differ from gross registrations. June 2026 is
context only because the annual report describes inactive-account removals.

## Sensitivity of test MAE (millions)

| Ceiling | Treatment | Bass | Logistic | External only |
|---:|---|---:|---:|---:|
| 62.16 | Proxy | 1.195 | 1.572 | 5.770 |
| 62.16 | Lower bound | 1.370 | 1.829 | 4.475 |
| 69.93 | Proxy | 0.634 | 5.926 | 3.804 |
| 69.93 | Lower bound | 0.305 | 6.788 | 2.724 |
| 77.70 | Proxy | 1.675 | 9.413 | 2.355 |
| 77.70 | Lower bound | 1.592 | 11.089 | 1.454 |

Bass leads in five of six comparisons. External only leads at 77.70 million
under one-sided penalties. Logistic overpredicts both central holdouts and
is particularly sensitive to the ceiling. Across scenarios the Bass social
coefficient ranges from 0.0236 to 0.0532 per month. Its peak shifts from
month 6.45 to 14.82, including a shift from 12.81 to 9.65 at the central
ceiling when lower bounds receive one-sided penalties. Six-month reporting
cannot resolve a precise peak. External-only growth peaks at month zero
by construction. Estimates beyond month 54 are extrapolations.

## Method and output definitions

- Follow the [source guide](../docs/sources.md) and [analytical models](../docs/mathematics.md).
  Approximate period ends measure elapsed months from June 30, 2021.
  Registrations are a proxy for adoption. Labels change and regular usage
  by unique individuals is unknown. Models assume constant coefficients,
  a fixed population and no abandonment.
- Fix the ceilings at 80%, 90% and 100% of the 77.7 million voice
  subscriptions reported at the training cutoff. These illustrative scales
  may differ from the eligible population. The central 90% was set in advance.
- Of eight training records through December 2024, fix the first lower
  bound at 6.58 million. Fit the other seven with equal weights. The primary
  proxy treatment takes all published values at face value. The sensitivity
  treatment clips positive residuals to zero for the four later lower bounds.
  Ordinary residuals are prediction minus published value.
- Minimize the sum of squared treatment residuals (objective_sse, millions
  squared) using nonnegative SciPy least squares. Logistic fixes p at zero
  and external only fixes q at zero. Keep the lowest finite converged cost
  across the fixed starts in [regression.py](../src/regression.py).
  All 60 starts converged. Status is SciPy's termination code. Boundary
  flags apply only to free coefficients at or below 1e-8 per month. None
  were flagged. Convergence alone cannot establish parameter reliability.
- [Model comparison](model_comparison.csv) reports ordinary MAE, root mean
  squared error and training R² (one minus residual over total sum of squares)
  against the same seven published proxies for both treatments. Peak rate
  is in millions per month. Peak and first passage times to 50% and 90%
  of each ceiling are months since the initial observation.
- Freeze all fits before scoring months 48 and 54. [Predictions](test_predictions.csv)
  report absolute errors and 100 times absolute error divided by the reported
  total. MAPE averages these percentages. [Monthly curves](fitted_curves.csv)
  cover months 0–54, including forecasts after month 42.

Run `python -m src.regression` from the repository root to regenerate the
three CSVs and `python -m pytest -q` to verify them.
