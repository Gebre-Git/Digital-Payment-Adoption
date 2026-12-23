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
