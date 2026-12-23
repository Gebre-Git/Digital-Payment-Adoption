# Digital payment adoption in Ethiopia

How well can outside influence and peer influence describe growth in reported
Telebirr registrations and predict the two 2025 totals?

Stage 2 prepares and validates the evidence for this question.

## Local setup

Run from the repository root with Python and uv installed.

```sh
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
python -m pytest -q
```

## Evidence and limitations

The [raw CSV](data/raw/telebirr.csv) records Ethio telecom totals in millions.
The [source guide](docs/sources.md) links each observation to its report.
The first eight observations cover June 2021 through December 2024. Both
2025 observations are held out for testing. June 2026 provides context only.

- Reporting period ends approximate observation dates. Five values marked
  `gt` are strict lower bounds. Other totals may be rounded.
- Labels vary across reports. Registrations do not establish how many
  distinct people regularly make payments.
- Two test dates give limited evidence of forecasting accuracy. Aggregate
  totals cannot establish what caused individual adoption decisions.

## Stage 5 theoretical experiments

Run `python -m src.experiments` to regenerate the [results](outputs/theoretical_results.csv).
All five scenarios use illustrative parameters with 100 initial adopters
among 100,000 potential adopters. Times are in months, rates in adopters
per month, and p and q in inverse months. No Telebirr observations enter
these calculations. See the [mathematical derivation](docs/mathematics.md).
