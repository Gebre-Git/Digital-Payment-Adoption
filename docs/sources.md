# Telebirr in Ethiopia | Stage 2 evidence and data guide

**Research question.** How well can a model of outside influence and peer influence describe the growth of reported Telebirr registrations? The source series is an indicator of adoption. One registration does not establish that a unique person regularly makes payments.

## Eleven observations from Ethio telecom

Each date is the end of the reporting period. These are approximate observation dates, particularly for the earliest release, which describes the first two months of service. The first observation follows launch. The month index begins there. FY denotes the full year and H1 the first half of the fiscal year. A greater-than sign preserves a lower bound in the source.

| Period end | Month | Millions | Use | Ethio telecom report |
|---|---:|---:|---|---|
| 2021-06-30 | 0 | &gt;6.58 | train | [2020/21 FY](https://www.ethiotelecom.et/%E1%8B%A8%E1%8A%A2%E1%89%B5%E1%8B%AE-%E1%89%B4%E1%88%8C%E1%8A%AE%E1%88%9D-2013-%E1%8B%93-%E1%88%9D-%E1%8B%93%E1%88%98%E1%89%B3%E1%8B%8A-%E1%8B%A8%E1%88%A5%E1%88%AB-%E1%8A%A0%E1%8D%88%E1%8C%BB%E1%8C%B8/) |
| 2021-12-31 | 6 | &gt;13 | train | [2021/22 H1](https://www.ethiotelecom.et/%E1%8B%A8%E1%8A%A2%E1%89%B5%E1%8B%AE-%E1%89%B4%E1%88%8C%E1%8A%AE%E1%88%9D-%E1%8B%A82014-%E1%89%A0%E1%8C%80%E1%89%B5-%E1%8B%93%E1%88%98%E1%89%B5-%E1%8B%A8%E1%88%98%E1%8C%80%E1%88%98%E1%88%AA%E1%8B%AB/3/) |
| 2022-06-30 | 12 | &gt;21.8 | train | [2021/22 FY](https://www.ethiotelecom.et/ethio-telecom-2014-efy-2021-22-annual-business-performance-summary-report/) |
| 2022-12-31 | 18 | &gt;27.2 | train | [2022/23 H1](https://www.ethiotelecom.et/2015-efy-2022-23-first-half-year-business-performance-summary-report/2/) |
| 2023-06-30 | 24 | 34.3 | train | [2022/23 FY](https://www.ethiotelecom.et/ethio-telecom-2022-23-annual-business-performance/4/) |
| 2023-12-31 | 30 | 41 | train | [2023/24 H1](https://www.ethiotelecom.et/ethio-telecom-2023-24-semi-annual-business-performance/5/) |
| 2024-06-30 | 36 | 47.5 | train | [2023/24 FY](https://www.ethiotelecom.et/ethio-telecom-2023-2024-annual-business-performance-report/3/) |
| 2024-12-31 | 42 | &gt;51.5 | train | [2024/25 H1](https://www.ethiotelecom.et/ethio-telecom-2024-25-semi-annual-business-performance-report/5/) |
| 2025-06-30 | 48 | 54.84 | test | [2024/25 FY](https://www.ethiotelecom.et/2024-25-fiscal-year-annual-performance-and-three-year-lead-growth-strategy-performance/5/) |
| 2025-12-31 | 54 | 58.61 | test | [2025/26 H1](https://www.ethiotelecom.et/ethio-telecom-2025-26-fiscal-year-first-half-year-business-performance-report/) |
| 2026-06-30 | 60 | 60.6 | context | [2025/26 FY](https://www.ethiotelecom.et/2025-26-budget-year-annual-business-performance-report/) |

**File conventions.** In telebirr.csv, millions stores the published number in millions. The qualifier gt indicates a strict lower bound. The qualifier reported indicates the number was published without a greater-than qualifier and could still be rounded. The source_label column preserves changes in terminology. Period, months and split are derived fields. Each source_url links to the corresponding official report. No interpolation, synthetic launch count or other provider is included.

## What the data already shows

- From June to December 2023 the reported total increased by 6.7 million, or about 1.12 million per month. From December 2023 to June 2024 it rose by 6.5 million, or about 1.08 million per month.
- June to December 2025 shows a smaller net increase of 3.77 million, about 0.63 million per month. This is compatible with slowing growth. Reporting changes could also affect the comparison. These averages cannot locate a precise peak.
- The 2025/26 annual report distinguishes 60.6 million onboarded customers from 19.48 million active over 90 days. It also mentions removing 6.85 million inactive accounts. Exclude June 2026 from the no-abandonment comparison. Do not add removed accounts back. The timing of the cleanup within the year is unclear.
- The December 2025 report gives 58.61 million total users and 4.69 million additions. The difference from June is only 3.77 million. Report the two test errors separately, with June 2025 as the cleaner check. Do not interpret net changes as gross new signups.

## Decisions before fitting

1. Fit only the eight observations through December 2024. For the simple illustrative fit, use the five published thresholds as approximate values and explicitly label the assumption. The first observed threshold of 6.58 million is an approximate starting condition. For a sensitivity check, keep that start fixed and penalize a later lower bound only when the prediction falls below it. Show if the estimated peak or ranking changes.
2. Compare the full Bass model with peer-only logistic and outside-only saturation using the same time origin and ceiling in each scenario. Use monthly rates. Keep the classroom illustration with 100 initial adopters and a population of 100,000 separate from the empirical series.
3. [Ethio telecom reported 77.7 million mobile voice subscriptions at the training cutoff](https://www.ethiotelecom.et/ethio-telecom-2024-25-semi-annual-business-performance-report/4/). For an illustrative market ceiling, use 90% of that scale (69.93 million) and test 80% and 100% (62.16 and 77.70 million). These are scenarios for incomplete versus broad reach. Phone subscriptions do not measure unique eligible users. Do not choose a ceiling by looking at test errors.
4. Freeze the fits before predicting June and December 2025. Report both predictions, absolute errors, MAE and MAPE. Two dates support a limited forecast check. Avoid a general accuracy claim or an independent machine learning model. If peak timing depends strongly on the assumed ceiling, report that range.
5. Compare time to 50% and 90% adoption under controlled changes in the two coefficients. Aggregate registrations alone cannot separate five causal effects or measure cost per additional adopter.

## Evidence for the five group topics

| Topic | Source | Defensible use |
|---|---|---|
| Promotion | [Ethio telecom reward campaigns](https://www.ethiotelecom.et/ethio-telecom-awards-two-modern-electric-cars-to-lucky-winners-2/) | The operator distributed prizes through Telebirr. This documents a possible external incentive. It does not measure additional registrations caused by rewards. |
| Useful features | [Telebirr money transfers](https://www.ethiotelecom.et/telebirr/send-money-telebirr/) | A customer can initiate a transfer with *127# or the app. Discuss access through different channels. |
| Friends and family | [Addis Ababa University study](https://etd.aau.edu.et/items/f1913c32-bf0e-4ae7-a305-b730bac4173a) | A 385-participant study in Addis Ababa reports a positive association with social influence. Its survey coefficients cannot be used as monthly Bass coefficients. |
| Government policy | [Ethio telecom service integration](https://www.ethiotelecom.et/ethio-telecom-upgrades-telebirr-app-to-telebirr-superapp-with-a-more-customer-experience-excelling-features/) | The national fuel subsidy scheme used Telebirr as a payment channel. Avoid claiming that all fuel customers had to use it. |
| Age and geography | [World Bank Global Findex, Ethiopia 2024 data dictionary](https://microdata.worldbank.org/index.php/catalog/7901/data-dictionary/F1) | Age, rural residence and mobile money ownership support a future subgroup analysis. The survey covers mobile money generally. |

**Theory.** [Frank M. Bass, Management Science 15(5), 215–227 (1969)](https://ideas.repec.org/a/inm/ormnsc/v15y1969i5p215-227.html) develops a model of first purchases. Applying it to first registrations is a modeling choice. The project guide supplies the fixed-population and no-abandonment assumptions.
