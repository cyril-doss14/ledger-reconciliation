import pandas as pd
import pytest

from src.generate import make_ledger, make_report
from src.reconcile import reconcile
from src.validate import DataError, check_ledger
from src.vat import vat_return


@pytest.fixture(scope="module")
def data():
    led = make_ledger(800)
    rep, planted = make_report(led)
    return led, rep, planted, reconcile(led, rep, "2026-03")


@pytest.mark.parametrize("kind", ["missing_in_report", "amount_mismatch", "timing", "duplicate_in_report"])
def test_every_planted_break_is_caught(data, kind):
    _, _, planted, br = data
    assert set(planted[kind]) <= set(br[br["break"] == kind].ref)


def test_rows_without_ref_are_matched(data):
    _, _, planted, br = data
    assert set(planted["ref_missing"]) <= set(br[br["break"] == "matched_without_ref"].ref)


def test_bank_only_rows_flagged(data):
    _, _, planted, br = data
    assert set(planted["missing_in_ledger"]) <= set(br[br["break"] == "missing_in_ledger"].ref)


def test_no_false_breaks_on_clean_data():
    led = make_ledger(300)
    rep = led[["ref", "date", "type", "gross"]].copy()
    assert reconcile(led, rep, "2026-03").query("`break` != 'matched_without_ref'").empty


def test_validation_catches_bad_gross():
    led = make_ledger(10)
    led.loc[0, "gross"] += 5
    with pytest.raises(DataError):
        check_ledger(led)


def test_vat_return_boxes():
    led = pd.DataFrame({"type": ["sale", "purchase"], "net": [100.0, 50.0], "vat": [20.0, 10.0]})
    v = vat_return(led).set_index("box").amount_gbp
    assert v[1] == 20 and v[4] == 10 and v[5] == 10 and v[6] == 100 and v[7] == 50
