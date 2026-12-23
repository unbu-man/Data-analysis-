import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pandas as pd
import pytest
from analyze import analyze, reconcile
from detail import DRIVERS, close, exports, predict
from generate_data import build


def test_deterministic_and_reconciles():
    a, b = build()
    x, y = build()
    assert a.equals(x) and b.equals(y)
    result, _, _ = analyze()
    assert len(result) == 36
    assert (
        abs(
            result.operating_profit.sum()
            - (result.revenue.sum() - result.cogs.sum() - result.opex.sum())
        )
        < 0.01
    )
    assert (
        abs(
            (
                result.revenue_variance_fav
                + result.cogs_variance_fav
                + result.opex_variance_fav
                - result.operating_profit_variance
            )
        ).max()
        < 0.01
    )


@pytest.mark.parametrize(
    "problem", ["duplicate", "orphan", "missing_both", "negative", "nan"]
)
def test_close_blockers(problem):
    a, b = build()
    if problem == "duplicate":
        a = pd.concat([a, a.iloc[:1]])
    if problem == "orphan":
        b = b.iloc[1:]
    if problem == "missing_both":
        a, b = a.iloc[1:], b.iloc[1:]
    if problem == "negative":
        a.loc[0, "cogs"] = -1
    if problem == "nan":
        a.loc[0, "opex"] = float("nan")
    with pytest.raises(ValueError):
        reconcile(a, b)


def test_zero_revenue():
    a, b = build()
    a.loc[0, "revenue"] = 0
    r = reconcile(a, b)
    assert r.loc[r.revenue == 0, "gross_margin_pct"].isna().all()


def test_detail():
    x = close(*exports())
    assert len(x) == 432
    y = x[x.month.str.startswith("2025")]
    assert y[DRIVERS].sum().sum() == -3777310
    assert (y.sales - y.sales0).sum() == 6446589


@pytest.mark.parametrize("problem", ["ticket", "ledger", "conflict"])
def test_unauthorized_changes(problem):
    x, t, l = exports()
    if problem == "ticket":
        t.loc[:, "ticket"] = ""
    if problem == "ledger":
        l.loc[0, "sales"] += 1
    if problem == "conflict":
        x.loc[432, "p"] += 1
    with pytest.raises(ValueError):
        close(x, t, l)


def test_forecast_does_not_see_future():
    x = close(*exports())
    y = x.groupby("month").sales.sum() / 100
    changed = y.copy()
    changed.loc["2025-03":] *= 9
    columns = ["last", "seasonal", "growth"]
    pd.testing.assert_frame_equal(
        predict(y).loc[:"2025-03", columns], predict(changed).loc[:"2025-03", columns]
    )
