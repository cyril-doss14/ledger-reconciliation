import json
from pathlib import Path

import pandas as pd

from .generate import main as generate
from .readme import put_results
from .reconcile import reconcile, summary
from .validate import check_ledger, check_report
from .vat import vat_return

RAW, OUT = Path("data/raw"), Path("results")


def main(period="2026-03", write_readme=True):
    OUT.mkdir(exist_ok=True)
    if not (RAW / "ledger.csv").exists():
        generate(RAW)
    led = check_ledger(pd.read_csv(RAW / "ledger.csv", parse_dates=["date"]))
    rep = check_report(pd.read_csv(RAW / "report.csv", parse_dates=["date"], keep_default_na=False))
    br = reconcile(led, rep, period)
    sm = summary(br)
    vr = vat_return(led)
    br.to_csv(OUT / "breaks.csv", index=False)
    vr.to_csv(OUT / "vat_return.csv", index=False)
    planted = pd.read_csv(RAW / "planted_breaks.csv", index_col=0)["refs"].fillna("").str.split(",").to_dict() if (RAW / "planted_breaks.csv").exists() else {}
    check = []
    for k, refs in planted.items():
        if k == "ref_missing":
            found = br[(br["break"] == "matched_without_ref") & br.ref.isin(refs)].ref.nunique()
        elif k == "missing_in_ledger":
            found = br[(br["break"] == k)].ref.isin(refs).sum()
        else:
            found = br[(br["break"] == k) & br.ref.isin(refs)].ref.nunique()
        check.append({"planted": k, "planted_count": len([r for r in refs if r]), "caught": int(found)})
    ck = pd.DataFrame(check)
    (OUT / "metrics.json").write_text(json.dumps({"ledger_rows": len(led), "report_rows": len(rep),
                                                   "breaks": sm.to_dict("records"), "planted_check": check}, indent=2, default=float))
    rep_md = f"""### Results (synthetic month {period})

{len(led):,} ledger rows against {len(rep):,} report rows.

**Breaks found**

{sm.to_markdown(index=False, floatfmt='.2f')}

**Planted breaks caught** (the generator records every break it planted)

{ck.to_markdown(index=False)}

**VAT return**

{vr.to_markdown(index=False, floatfmt=',.2f')}
"""
    (OUT / "REPORT.md").write_text(rep_md)
    if write_readme:
        put_results(rep_md)
    return br, ck


if __name__ == "__main__":
    print(main()[1])
