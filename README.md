# Ledger-to-Report Reconciliation

A Python reconciliation pipeline that classifies mismatches and produces a VAT summary.

## Key results

<!-- KEY:START -->
| Metric | Value |
|---|---:|
| Synthetic ledger rows | 2,000 |
| Synthetic report rows | 1,999 |
| Seeded breaks detected | 51/51 |
<!-- KEY:END -->

![Seeded discrepancies detected by break type](results/breaks.png)

[![GitHub Actions](https://github.com/cyril-doss14/ledger-reconciliation/actions/workflows/ci.yml/badge.svg)](https://github.com/cyril-doss14/ledger-reconciliation/actions/workflows/ci.yml) ![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB) [![MIT licence](https://img.shields.io/badge/Licence-MIT-28704A)](LICENSE)

## Problem

Identify differences between a ledger and a transaction report and keep the reasons traceable.

## Data

The project generates a synthetic transaction ledger and corresponding report with known discrepancies.

## Approach

Validate input fields and monetary totals, match transactions by reference, then use a date-and-amount fallback for missing references. Classify each remaining break.

## Results

<!-- RESULTS:START -->
2,000 ledger rows against 1,999 report rows.

**Breaks found**

| break               |   count |   net_diff |
|:--------------------|--------:|-----------:|
| amount_mismatch     |      10 |      54.68 |
| duplicate_in_report |       5 |    1013.68 |
| matched_without_ref |      10 |       0.00 |
| missing_in_ledger   |       6 |     138.59 |
| missing_in_report   |      12 |   -1921.49 |
| timing              |       8 |       0.00 |

**Planted breaks caught** (the generator records every break it planted)

| planted             |   planted_count |   caught |
|:--------------------|----------------:|---------:|
| missing_in_report   |              12 |       12 |
| amount_mismatch     |              10 |       10 |
| timing              |               8 |        8 |
| duplicate_in_report |               5 |        5 |
| ref_missing         |              10 |       10 |
| missing_in_ledger   |               6 |        6 |

**VAT return**

|   box | description                   |   amount_gbp |
|------:|:------------------------------|-------------:|
|     1 | VAT due on sales              |    22,831.06 |
|     2 | VAT due on EU acquisitions    |         0.00 |
|     3 | Total VAT due (1 + 2)         |    22,831.06 |
|     4 | VAT reclaimed on purchases    |    11,846.34 |
|     5 | Net VAT to pay (3 − 4)        |    10,984.72 |
|     6 | Total sales excluding VAT     |   156,677.00 |
|     7 | Total purchases excluding VAT |    81,933.00 |
|     8 | Supplies to EU                |         0.00 |
|     9 | Acquisitions from EU          |         0.00 |

A fresh run caught all 51 seeded cases across the six categories below. All nine Python tests passed. The ledger and report were generated from synthetic data.
<!-- RESULTS:END -->

## What I'd do next

Test with a larger synthetic ledger containing partial settlements and ambiguous reference matches.

## How to run

The run generates its synthetic input if the ledger is missing. Use `make data` to regenerate it.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
make setup
make run
make test
```

Metrics and charts go to `results/`. Runs update the results in this README.

## What I learned

- I separate validation errors from reconciliation breaks.
- I keep the generated ground truth so I can check every break category.
- I use the fallback only when the reference cannot be matched.
