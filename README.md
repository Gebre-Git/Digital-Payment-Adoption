# Digital payment adoption in Ethiopia

How well does the Bass diffusion model describe growth in reported Telebirr
registrations, and how well does it predict the next two reporting periods
compared with logistic and external-only models?

**Bass had the lowest mean absolute error in the predefined central scenario.**
Its forecasts exceeded the June and December 2025 totals by 0.89 and 0.38
million registrations. Two forecasts provide a limited check on future performance.

![Three fitted curves with Telebirr training observations through December 2024 and two 2025 forecasts](outputs/figures/03_telebirr_model_fit.png)

[Verify the project](#verify-the-project) · [Research notebook](notebooks/adoption.ipynb) · [Results and interpretation](docs/results.md) · [Original six figures](outputs/figures/overview.png)

## Data and study design

The [dataset](data/raw/telebirr.csv) contains 11 half-year observations from
Ethio telecom. The [source guide](docs/sources.md) links each value to the
original report and preserves changes in terminology. Registrations are a
proxy for adoption. A registration does not establish regular payment activity.

| Period | Observations | Use |
|---|---:|---|
| June 2021–December 2024 | 8 | Fix the initial count at 6.58 million and fit the next seven observations |
| June and December 2025 | 2 | Evaluate frozen forecasts separately and together |
| June 2026 | 1 | Context only because the annual report describes inactive-account removals |

[Ethio telecom’s 2024/25 half-year report](https://www.ethiotelecom.et/ethio-telecom-2024-25-semi-annual-business-performance-report/4/)
provided a reference scale of 77.7 million mobile voice subscriptions.
The central ceiling of 69.93 million represents 90% of that scale.
Sensitivity cases use 62.16 and 77.70 million. All ceilings were set before scoring.

Five published values are lower bounds. The primary analysis uses their
thresholds as approximate counts. The sensitivity analysis fixes the same
initial count and penalizes only shortfalls at the four later lower bounds.

## Mathematical model

Following [Bass (1969), Management Science, 15(5), 215–227](https://ideas.repec.org/a/inm/ormnsc/v15y1969i5p215-227.html),
let $A(t)$ denote cumulative registrations in millions, $N$ the fixed
market ceiling in millions and $t$ months since June 30, 2021. The external
coefficient $p$ and social coefficient $q$ have units of inverse months.

$$
\frac{dA}{dt}=\left(p+q\frac{A}{N}\right)(N-A),\qquad A(0)=A_0.
$$

For a growing trajectory, define $F_0=A_0/N$ and $R_0=(p+qF_0)/(1-F_0)$.
The analytical solution is

$$
A(t)=N\frac{R_0-p e^{-(p+q)t}}{R_0+q e^{-(p+q)t}}.
$$

Setting $p=0$ yields logistic growth and setting $q=0$ gives external-only
growth. The [derivation](docs/mathematics.md) covers constant solutions,
peak rates and times to adoption thresholds. Tests compare the solution
with independent numerical integration and check derivative convergence.

## Findings

### Illustrative experiments

With 100 initial adopters among 100,000 people, the baseline reaches 90%
adoption in 45.01 months. Doubling $p$ alone reduces this to 35.60 months.
Doubling $q$ alone reduces it to 26.99 months. These are controlled
[theoretical scenarios](outputs/theoretical_results.csv) with illustrative parameters.

### Original 2025 holdout

Nonnegative nonlinear least squares used multiple deterministic starts for
each of 18 fits. The central proxy results below report training and test
errors in millions, except mean absolute percentage error (MAPE).

| Model | $p$ | $q$ | Train RMSE | Test MAE | Test RMSE | Test MAPE |
|---|---:|---:|---:|---:|---:|---:|
| Bass | 0.013854 | 0.036154 | 0.623 | 0.634 | 0.682 | 1.13% |
| External only | 0.025842 | 0 | 2.283 | 3.804 | 3.846 | 6.68% |
| Logistic | 0 | 0.087140 | 3.501 | 5.926 | 5.930 | 10.47% |

The central Bass estimate peaks around July 2022 at 1.21 million registrations
per month. Across the six sensitivity cases its peak ranges from month 6.45
to 14.82. Bass has the lowest test MAE in five cases. External only leads
at the highest ceiling under one-sided penalties.

![Test MAE across three ceilings and two lower-bound treatments, with the minimum in each row outlined](outputs/figures/06_sensitivity_analysis.png)

[All 18 fits](outputs/model_comparison.csv) · [Forecasts by date](outputs/test_predictions.csv) · [Monthly curves](outputs/fitted_curves.csv) · [Regression methods](outputs/regression_summary.md)

### Extended validation

A linear benchmark continues the last two observations' slope. With both
2025 forecasts frozen in December 2024, its MAE was 0.775 million versus
0.634 million for Bass. A separate expanding window starts with five
observations, predicts one half-year ahead and adds each new observation
before the next forecast. The ceilings are retrospective assumptions for
origins before December 2024.

Bass had the lowest central MAE across five targets (0.697 million versus
0.838 for linear). **Linear was closer on three dates.** Excluding the
December 2024 lower bound from scoring shifted the advantage to linear
(0.4225 versus 0.7785 million). Only four targets remain in that comparison.

![Mean absolute errors for the original holdout and two expanding-window score sets](outputs/figures/07_validation_comparison.png)

[Predictions](outputs/validation_predictions.csv) · [Metrics](outputs/validation_metrics.csv) · [Errors by date](outputs/figures/08_expanding_errors.png)

## Verify the project

From the repository root, run `python -m src.check_evidence` with Python 3.14.
This offline check uses only the standard library. It compares the CSV with
the [evidence guide](docs/sources.md) and checks both files against the
SHA-256 digests of the supplied originals. It verifies eight training dates,
two 2025 test dates, the June 2026 context row and all five lower bounds.

A failure exits with status 1. Compare the named file with the original in
commit `8941bed` before accepting any replacement. Check line endings if the
text looks identical. The check verifies the local snapshot only and does
not contact the publisher.

To run the same tests as GitHub Actions without installing Jupyter, use a
fresh environment in a POSIX shell.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m pip check
MPLBACKEND=Agg python -m pytest -q
git diff --exit-code --stat HEAD
```

Run the last command from a clean checkout to detect changes to tracked
files during testing. Before committing, clear notebook outputs and review
`git diff --cached` for student IDs and private material. The automated
notebook check only detects saved code outputs.

## Reproduce the analysis

Run from the repository root. The workflow uses the bundled data and
overwrites generated CSVs and figures. The commands below use a POSIX shell.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.experiments
python -m src.regression
python -m src.plots
python -m src.validation
python -m src.validation_plots
python -m pytest -q
```

For an interactive walkthrough, run `jupyter notebook notebooks/adoption.ipynb`
in the same environment and execute all cells from the top. The notebook
calls the project modules. The plotting command reads the saved tables
and exports 300 DPI PNGs, editable SVGs and vector PDFs.

Verified with Python 3.14.10, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1,
Matplotlib 3.11.2, pytest 9.2.0 and Jupyter 1.1.1. The
[requirements](requirements.txt) pin these direct dependencies. Transitive
dependencies, platform libraries and fonts can still affect results and rendering.

## Repository structure

```text
data/raw/          Original Telebirr observations
docs/              Evidence, mathematical derivation and interpretation
notebooks/         End-to-end Jupyter workflow
src/               Analytical models, experiments, regression and plotting
tests/             Data, numerical, holdout and export checks
outputs/           Results tables and regression summary
outputs/figures/   Eight figures in three formats and the original contact sheet
```

## Limitations and future research

Compare Bass with linear extrapolation on future reporting periods. Aggregate associations
cannot establish causal effects of promotion or peer influence. The analysis
has no cost data. Voice subscriptions may overstate the number of eligible
individuals, and account removals violate the assumption of irreversible adoption.

Evaluate additional comparable holdouts as reports become available.
Separate onboarding from active use and account closures, then assess
whether a model with attrition improves forecasts. Intervention and cost
records would be needed to compare policy effectiveness and cost efficiency.
