"""Generate a synthetic ledger and a bank/processor report with known breaks.

Everything here is synthetic on purpose: real ledgers are confidential, and
planting breaks we know about lets the tests prove each one is caught.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RATES = {"S": 0.20, "R": 0.05, "Z": 0.0}  # standard, reduced, zero-rated


def make_ledger(n=2000, month="2026-03", seed=7) -> pd.DataFrame:
    r = np.random.default_rng(seed)
    start = pd.Timestamp(f"{month}-01")
    days = pd.Timestamp(start + pd.offsets.MonthEnd(0)).day
    kind = r.choice(["sale", "purchase"], n, p=[0.65, 0.35])
    code = r.choice(list(RATES), n, p=[0.7, 0.1, 0.2])
    net = np.round(r.gamma(2.0, 60.0, n), 2)
    vat = np.round(net * np.vectorize(RATES.get)(code), 2)
    return pd.DataFrame({
        "ref": [f"TX{100000 + i}" for i in range(n)],
        "date": start + pd.to_timedelta(r.integers(0, days, n), "D"),
        "type": kind, "vat_code": code, "net": net, "vat": vat, "gross": np.round(net + vat, 2),
        "counterparty": r.choice(["Acme Ltd", "Brightside plc", "Cole & Co", "Dunmore LLP", "Evergreen Foods"], n),
    })


def make_report(ledger: pd.DataFrame, seed=11) -> tuple[pd.DataFrame, dict]:
    """The bank/processor view of the same month, with planted breaks."""
    r = np.random.default_rng(seed)
    rep = ledger[["ref", "date", "type", "gross"]].copy()
    idx = r.permutation(len(rep))
    planted = {
        "missing_in_report": list(rep.ref.iloc[idx[:12]]),
        "amount_mismatch": list(rep.ref.iloc[idx[12:22]]),
        "timing": list(rep.ref.iloc[idx[22:30]]),
        "duplicate_in_report": list(rep.ref.iloc[idx[30:35]]),
        "ref_missing": list(rep.ref.iloc[idx[35:45]]),
    }
    rep = rep[~rep.ref.isin(planted["missing_in_report"])]
    m = rep.ref.isin(planted["amount_mismatch"])
    rep.loc[m, "gross"] = (rep.loc[m, "gross"] + r.choice([-1, 1], m.sum()) * r.uniform(0.5, 25, m.sum())).round(2)
    t = rep.ref.isin(planted["timing"])
    rep.loc[t, "date"] = rep.loc[t, "date"] + pd.offsets.MonthBegin(1)  # settles next month
    rep = pd.concat([rep, rep[rep.ref.isin(planted["duplicate_in_report"])]], ignore_index=True)
    rm = rep.ref.isin(planted["ref_missing"])
    rep.loc[rm, "ref"] = ""  # processor dropped the reference
    extra = pd.DataFrame({"ref": [f"BANK{i}" for i in range(6)], "date": ledger.date.min() + pd.to_timedelta(r.integers(0, 28, 6), "D"),
                          "type": "purchase", "gross": np.round(r.uniform(5, 40, 6), 2)})  # bank charges not in the ledger
    planted["missing_in_ledger"] = list(extra.ref)
    return pd.concat([rep, extra], ignore_index=True).sample(frac=1, random_state=seed).reset_index(drop=True), planted


def main(out=Path("data/raw")):
    out.mkdir(parents=True, exist_ok=True)
    led = make_ledger()
    rep, planted = make_report(led)
    led.to_csv(out / "ledger.csv", index=False)
    rep.to_csv(out / "report.csv", index=False)
    pd.Series({k: ",".join(v) for k, v in planted.items()}).to_csv(out / "planted_breaks.csv", header=["refs"])
    print(f"Wrote {len(led)} ledger rows and {len(rep)} report rows to {out}")


if __name__ == "__main__":
    main()
