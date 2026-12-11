"""A VAT-return style table (the nine boxes of a UK VAT return) from the ledger.
EU boxes 2, 8 and 9 are zero for a UK-only business after 2021."""
import pandas as pd


def vat_return(ledger: pd.DataFrame) -> pd.DataFrame:
    s, p = ledger[ledger.type == "sale"], ledger[ledger.type == "purchase"]
    b1, b4 = s.vat.sum(), p.vat.sum()
    boxes = [
        (1, "VAT due on sales", b1), (2, "VAT due on EU acquisitions", 0.0), (3, "Total VAT due (1 + 2)", b1),
        (4, "VAT reclaimed on purchases", b4), (5, "Net VAT to pay (3 − 4)", b1 - b4),
        (6, "Total sales excluding VAT", s.net.sum()), (7, "Total purchases excluding VAT", p.net.sum()),
        (8, "Supplies to EU", 0.0), (9, "Acquisitions from EU", 0.0),
    ]
    t = pd.DataFrame(boxes, columns=["box", "description", "amount_gbp"])
    t["amount_gbp"] = t.amount_gbp.round(2)
    t.loc[t.box.isin([6, 7, 8, 9]), "amount_gbp"] = t.loc[t.box.isin([6, 7, 8, 9]), "amount_gbp"].round(0)  # whole pounds
    return t
