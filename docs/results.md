# Adoption dynamics and Telebirr forecasts

## Illustrative scenarios

With 100 initial adopters and a ceiling of 100,000, the baseline reaches
90% adoption in 45.01 months. Doubling the external coefficient from 0.01
to 0.02 per month shortens this to 35.60 months. Doubling the social
coefficient from 0.09 to 0.18 instead shortens it to 26.99 months and
raises peak growth from 2,778 to 5,014 adopters per month.

Social influence alone takes 101.16 months to reach 90% because the
initial group is small. External influence alone peaks at the outset and
reaches 90% at month 230.16, beyond the 120 months shown in
[Figure 1](../outputs/figures/01_adoption_curves.svg).
[Figure 2](../outputs/figures/02_adoption_rates.svg) shows the analytical peaks.
These comparisons hold the other inputs fixed. They do not measure the
effect or cost of any real intervention.

## Telebirr registrations

Let $A$ denote millions of registrations and $t$ months since June 30, 2021.
The predefined central scenario fixes the ceiling at 69.93 million, 90% of
the mobile voice subscription count at the December 2024 cutoff.
Treating published lower bounds as approximate observations gives the
following [Bass fit](../outputs/figures/03_telebirr_model_fit.svg), with
both coefficients in inverse months.

$$
\frac{dA}{dt}=\left(0.013854+0.036154\frac{A}{69.93}\right)(69.93-A),
\qquad A(0)=6.58.
$$

The fitted rate peaks at **1.209 million registrations per month** around
month 12.81 (July 2022). This is a model estimate between reporting dates.
The seven post-initial training residuals have an RMSE of 0.623 million.

## Out-of-sample comparison

[June and December 2025 forecasts](../outputs/figures/04_forecast_validation.svg)
from Bass were 55.73 and 58.99 million, respectively. Both exceeded the
reported totals of 54.84 and 58.61 million. Logistic overpredicted both
totals and external only underpredicted both.

| Central proxy model | Test MAE (millions) | Test MAPE |
|---|---:|---:|
| Bass | 0.634 | 1.13% |
| External only | 3.804 | 6.68% |
| Logistic | 5.926 | 10.47% |

[These errors](../outputs/figures/05_prediction_errors.svg) cover only two dates.
December's reported additions exceed the change in totals, making June the
cleaner comparison. The [source guide](sources.md) describes the inactive
account removals that motivated excluding June 2026.

## Sensitivity and recommendation

[Figure 6](../outputs/figures/06_sensitivity_analysis.svg) compares three
ceilings under two treatments. Keeping the initial count fixed and penalizing
later lower bounds only for shortfalls reduces central Bass MAE to 0.305
million and moves its peak to month 9.65. Across all six cases the Bass
peak ranges from month 6.45 to 14.82. Bass has the lowest MAE in five cases.
At 77.70 million with one-sided penalties, external only leads with 1.454
million versus 1.592 million for Bass.

Use the predefined central Bass fit as a provisional short-term benchmark.
Report the sensitivity range alongside it and evaluate additional comparable
periods before relying on longer forecasts. Voice subscriptions are an
uncertain proxy for market size. Registrations may include inactive accounts,
and removals violate the model's no-abandonment assumption. The coefficients
describe associations in aggregate growth. Establishing causal effects or
cost efficiency would require intervention evidence and cost data.

Run `python -m src.plots` from the repository root to rebuild the
[figure overview](../outputs/figures/overview.png) and individual graphics
from saved results without fitting models.

## Extended validation against linear extrapolation

The linear benchmark extends the slope of the last two available totals
without a ceiling. In the original December 2024 freeze, 47.5 and 51.5
million imply a six-month gain of 4 million. Forecasts of 55.5 and 59.5
million give MAE 0.775 million, RMSE 0.783 million and MAPE 1.36%.
Both forecasts use the same history. The original nonlinear results are unchanged.

For the expanding window, start with five observations through June 2023.
Predict the next six-month total, then add that observation and refit.
The five targets span December 2023 through December 2025. Only the last
fit includes June 2025. The two designs share dates and must not be pooled.
June 2026 stays excluded. All extended fits use published thresholds as proxies.

| Model | MAE (millions) | RMSE (millions) | MAPE | MAE excluding the lower-bound target |
|---|---:|---:|---:|---:|
| Bass | 0.697 | 0.827 | 1.47% | 0.7785 |
| Linear | 0.838 | 1.189 | 1.64% | 0.4225 |
| External only | 3.680 | 3.711 | 7.34% | 3.6725 |
| Logistic | 5.463 | 5.484 | 10.93% | 5.3778 |

At the central ceiling, linear extrapolation is closer on three of five
[forecast dates](../outputs/figures/08_expanding_errors.png). December 2024
drives the [aggregate ranking](../outputs/figures/07_validation_comparison.png).
Linear predicts 54.00 million and Bass 51.87 million against a published
lower bound of 51.5 million. Both clear the threshold, so the true errors
are unknown. Omitting this target from scoring alone reverses the ranking.
The threshold remains in later training histories.

The ceilings derive from December 2024 information. For earlier origins
they are retrospective assumptions, so those comparisons cannot establish
real-time forecasting performance. No future registration totals enter a fit.
Across the other two ceilings, Bass MAE rises to 1.178 million (62.16)
and 1.040 million (77.70), both above linear's 0.838 million. Keep linear
as a short-term benchmark and compare both approaches prospectively.

[Individual forecasts](../outputs/validation_predictions.csv) include the
cutoff, history length and target qualifier. [Aggregate metrics](../outputs/validation_metrics.csv)
use a blank ceiling for linear. The expanding_reported rows rescore the
same predictions on the four targets without a greater-than qualifier.
