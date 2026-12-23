"""Reconcile a twelve-month close against a frozen management budget."""

from pathlib import Path

import numpy as np
import pandas as pd
from generate_data import build

ROOT = Path(__file__).resolve().parents[1]
KEY = ["month", "profit_center"]
FIELDS = ["revenue", "cogs", "opex"]
EFFECTS = ["revenue_variance_fav", "cogs_variance_fav", "opex_variance_fav"]


def reconcile(actual, budget):
    expected = pd.MultiIndex.from_product(
        [
            [f"2025-{m:02}" for m in range(1, 13)],
            ["Retail", "Distribution", "Manufacturing"],
        ],
        names=KEY,
    )
    for source, frame, suffix in [
        ("actual", actual, ""),
        ("budget", budget, "_budget"),
    ]:
        values = frame[[k + suffix for k in FIELDS]]
        if frame.duplicated(KEY).any():
            raise ValueError(f"Duplicate {source} key")
        if (
            frame[KEY].isna().any().any()
            or not np.isfinite(values.to_numpy(float)).all()
            or (values < 0).any().any()
        ):
            raise ValueError(f"Review missing, invalid or negative {source} entries")
    r = actual.merge(budget, how="outer", on=KEY, validate="one_to_one", indicator=True)
    orphan = r.loc[r._merge != "both", KEY + ["_merge"]]
    if len(orphan):
        raise ValueError("Unmatched keys: " + str(orphan.to_dict("records")))
    if not expected.sort_values().equals(r.set_index(KEY).index.sort_values()):
        raise ValueError("Closed calendar or center list incomplete or unexpected")
    r = r.drop(columns="_merge")
    for source, suffix in [(actual, ""), (budget, "_budget")]:
        for field in FIELDS:
            k = field + suffix
            if abs(r[k].sum() - source[k].sum()) >= 0.005:
                raise ValueError(f"Control total mismatch for {k}")
        r["gross_profit" + suffix] = r["revenue" + suffix] - r["cogs" + suffix]
        r["operating_profit" + suffix] = r["gross_profit" + suffix] - r["opex" + suffix]
    for k, action in zip(FIELDS, [1, -1, -1]):
        r[k + "_variance_fav"] = action * (r[k] - r[k + "_budget"])
    r["operating_profit_variance"] = r.operating_profit - r.operating_profit_budget
    r["gross_margin_pct"] = 100 * r.gross_profit / r.revenue.where(r.revenue > 0)
    if (r[EFFECTS].sum(axis=1) - r.operating_profit_variance).abs().max() >= 0.005:
        raise ValueError("Profit bridge failed")
    return r.round(2)


def analyze(actual=None, budget=None, out=ROOT / "outputs"):
    if actual is None and budget is None:
        actual, budget = build()
    if actual is None or budget is None:
        raise ValueError("Supply both extracts")
    r = reconcile(actual, budget)
    center = (
        r.groupby("profit_center")[
            FIELDS
            + [
                "operating_profit",
                "operating_profit_budget",
                *EFFECTS,
                "operating_profit_variance",
            ]
        ]
        .sum()
        .round(2)
    )
    center["margin_pct"] = (
        100 * center.operating_profit / center.revenue.where(center.revenue > 0)
    ).round(2)
    worst = center.operating_profit_variance.idxmin()
    x = center.loc[worst]
    memo = f"""# FY2025 close review | Simulated · draft for the controller

Revenue was USD {r.revenue.sum():,.2f}. Operating profit of USD {r.operating_profit.sum():,.2f} was USD {r.operating_profit_variance.sum():+,.2f} against plan.

**First review {worst}** (lowest annual variance, USD {x.operating_profit_variance:+,.2f}). The profit effects in USD were revenue {x.revenue_variance_fav:+,.2f}, cost of goods {x.cogs_variance_fav:+,.2f} and operating expense {x.opex_variance_fav:+,.2f}.

**Decision requested** — Assign the center controller to reconcile invoices and accruals to the ledger before next close. Ask Operations for units, mix and standard costs before changing purchasing or pricing. These summaries alone cannot establish supplier inflation.

The two exports pass key and total checks. Ledger sign-off remains outstanding. This is a fictional practice case.
"""
    out.mkdir(exist_ok=True, parents=True)
    for name, table in [
        ("monthly_finance", r),
        ("variance", r[KEY + EFFECTS + ["operating_profit_variance"]]),
        ("centers", center.reset_index()),
    ]:
        table.to_csv(out / (name + ".csv"), index=False)
    (out / "manager_brief.md").write_text(memo, encoding="utf-8")
    return r, center.reset_index(), memo


if __name__ == "__main__":
    print(analyze()[2])
