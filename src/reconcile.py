"""Match ledger to report and classify every break.

Pass 1: exact reference match, then compare amount and period.
Pass 2: rows with no usable reference are matched on type + amount within a
        3-day window, one-to-one, closest date first.
"""
import pandas as pd

TOL = 0.01


def reconcile(ledger: pd.DataFrame, report: pd.DataFrame, period: str) -> pd.DataFrame:
    led = ledger.copy()
    rep = report.copy().reset_index(drop=True)
    rep["rid"] = rep.index
    rep["ref"] = rep["ref"].fillna("").astype(str)
    rep["dup"] = rep.duplicated(["ref", "gross", "date"], keep="first") & rep.ref.ne("")
    out = []

    for _, d in rep[rep.dup].iterrows():
        out.append({"break": "duplicate_in_report", "ref": d.ref, "ledger_gross": None, "report_gross": d.gross, "diff": d.gross})
    cand = rep[~rep.dup]

    by_ref = cand[cand.ref.ne("")].set_index("ref")
    used = set()
    unmatched_led = []
    for _, l in led.iterrows():
        if l.ref in by_ref.index:
            d = by_ref.loc[l.ref]
            d = d.iloc[0] if isinstance(d, pd.DataFrame) else d
            used.add(int(d.rid))
            if abs(l.gross - d.gross) > TOL:
                out.append({"break": "amount_mismatch", "ref": l.ref, "ledger_gross": l.gross, "report_gross": d.gross, "diff": round(d.gross - l.gross, 2)})
            elif pd.Timestamp(d.date).strftime("%Y-%m") != period:
                out.append({"break": "timing", "ref": l.ref, "ledger_gross": l.gross, "report_gross": d.gross, "diff": 0.0})
        else:
            unmatched_led.append(l)

    pool = cand[cand.ref.eq("") & ~cand.rid.isin(used)].copy()
    for l in unmatched_led:
        m = pool[(pool.type == l.type) & ((pool.gross - l.gross).abs() <= TOL) &
                 ((pd.to_datetime(pool.date) - pd.Timestamp(l.date)).abs() <= pd.Timedelta(days=3))]
        if len(m):
            best = (pd.to_datetime(m.date) - pd.Timestamp(l.date)).abs().idxmin()
            used.add(int(pool.loc[best, "rid"]))
            pool = pool.drop(best)
            out.append({"break": "matched_without_ref", "ref": l.ref, "ledger_gross": l.gross, "report_gross": l.gross, "diff": 0.0})
        else:
            out.append({"break": "missing_in_report", "ref": l.ref, "ledger_gross": l.gross, "report_gross": None, "diff": -l.gross})

    for _, d in cand[~cand.rid.isin(used)].iterrows():
        out.append({"break": "missing_in_ledger", "ref": d.ref, "ledger_gross": None, "report_gross": d.gross, "diff": d.gross})
    return pd.DataFrame(out, columns=["break", "ref", "ledger_gross", "report_gross", "diff"])


def summary(breaks: pd.DataFrame) -> pd.DataFrame:
    return breaks.groupby("break").agg(count=("ref", "size"), net_diff=("diff", "sum")).reset_index()
