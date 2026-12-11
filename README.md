# Ledger-to-report reconciliation

A tested Python pipeline that does month-end reconciliation: it matches a company's transaction **ledger** against the **bank or payment-processor report**, classifies every difference, and builds a **VAT-return table** (the nine boxes of a UK return) from the ledger.

## Why synthetic data

Real ledgers are confidential. `src/generate.py` builds a realistic month (sales and purchases, standard, reduced and zero VAT rates, five counterparties) and a report of the same month with **planted breaks**, recording exactly which ones it planted. That lets the tests and the run prove that every type of break is caught.

## Break types

| Break | What it means | How it's found |
|---|---|---|
| `missing_in_report` | In the ledger, never settled | No reference match and no amount + date match |
| `missing_in_ledger` | Settled but never booked (e.g. bank charges) | Report row nothing matched to |
| `amount_mismatch` | Same reference, different amount | Reference match, gross differs by more than 1p |
| `timing` | Booked this month, settled next month | Reference match, report date in a later period |
| `duplicate_in_report` | Settled twice | Same reference, amount and date in the report twice |
| `matched_without_ref` | Report lost the reference but the payment is there | Same type and amount within ±3 days, closest date first |

Inputs are validated first: required columns, unique ledger references, and net + VAT = gross on every row.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
make setup
make data   # generate a synthetic month
make run    # reconcile, check planted breaks, build the VAT table; updates this README
make test
```

To use your own files, replace `data/raw/ledger.csv` (`ref,date,type,vat_code,net,vat,gross`) and `data/raw/report.csv` (`ref,date,type,gross`).

## Results

<!-- RESULTS:START -->
### Results (synthetic month 2026-03)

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
