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
_Run `make data run` to fill this section._
<!-- RESULTS:END -->
