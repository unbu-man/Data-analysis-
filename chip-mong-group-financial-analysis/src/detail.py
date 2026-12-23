"""Separate retail exercise. Fictional POS summaries, approved plan and GL controls."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KEY = ["month", "branch", "category"]
DRIVERS = ["volume", "price", "unit_cost", "expense"]


def exports():
    rng = np.random.default_rng(7)
    rows = []
    for i, month in enumerate(pd.date_range("2022-01-01", periods=48, freq="MS")):
        seasonal = [1, 0.92, 1, 1.22, 1, 0.97, 0.93, 0.96, 1, 1.08, 1.11, 1.27][
            month.month - 1
        ]
        for branch, size in [("Central", 1.3), ("North", 1), ("South", 0.8)]:
            for cat, p, c in [
                ("Food", 700, 450),
                ("Drinks", 400, 250),
                ("Home", 1300, 840),
            ]:
                q = round(2100 * size * seasonal * (1 + 0.045 * (i // 12)))
                actual = round(q * rng.uniform(0.95, 1.11))
                shock = month.year == 2025 and cat == "Food"
                discount = month.year == 2025 and branch == "South"
                op = round(q * (p - c) * 0.6)
                rows.append(
                    [
                        month.strftime("%Y-%m"),
                        branch,
                        cat,
                        q,
                        p,
                        c,
                        op,
                        actual,
                        p + int(rng.integers(-6, 7)) - (20 if discount else 0),
                        c + int(rng.integers(-4, 7)) + (44 if shock else 0),
                        round(op * rng.uniform(0.96, 1.07)),
                    ]
                )
    df = pd.DataFrame(rows, columns=KEY + ["q0", "p0", "c0", "e0", "q", "p", "c", "e"])
    ledger = pd.DataFrame(
        dict(month=df.month, sales=df.q * df.p, cogs=df.q * df.c, opex=df.e)
    )
    ledger = ledger.groupby("month", as_index=False).sum()
    raw = pd.concat([df, df.iloc[[2]]], ignore_index=True)
    fix = raw.loc[[410], KEY + ["c"]].copy()
    fix["ticket"] = "FIN-041"
    raw.loc[410, "c"] = np.nan
    return raw, fix, ledger


def close(raw, fix, ledger):
    x = raw.drop_duplicates().copy()
    if x.duplicated(KEY).any() or fix.duplicated(KEY).any():
        raise ValueError("Conflicting business keys")
    if fix.ticket.isna().any() or not fix.ticket.eq("FIN-041").all():
        raise ValueError("Check correction approval")
    patch = fix.set_index(KEY).c
    x = x.set_index(KEY)
    if not patch.index.sort_values().equals(x[x.c.isna()].index.sort_values()):
        raise ValueError("Need exact supporting ticket for every missing cost")
    x["c"] = x.c.fillna(patch)
    grid = pd.MultiIndex.from_product(
        [
            pd.date_range("2022-01-01", periods=48, freq="MS").strftime("%Y-%m"),
            ["Central", "North", "South"],
            ["Food", "Drinks", "Home"],
        ],
        names=KEY,
    )
    if not grid.sort_values().equals(x.index.sort_values()):
        raise ValueError("Unexpected reporting grid")
    if (
        not np.isfinite(x.values).all()
        or (x < 0).any().any()
        or (x % 1 != 0).any().any()
    ):
        raise ValueError("Review units or cents")
    x = x.astype("int64").reset_index()
    for s in ("", "0"):
        x["sales" + s] = x["q" + s] * x["p" + s]
        x["cogs" + s] = x["q" + s] * x["c" + s]
        x["opex" + s] = x["e" + s]
        x["profit" + s] = x["sales" + s] - x["cogs" + s] - x["opex" + s]
    check = x.groupby("month")[["sales", "cogs", "opex"]].sum()
    if not check.equals(ledger.set_index("month").sort_index()[check.columns]):
        raise ValueError("Stop release: ledger mismatch")
    x["volume"] = (x.q - x.q0) * (x.p0 - x.c0)
    x["price"] = x.q * (x.p - x.p0)
    x["unit_cost"] = x.q * (x.c0 - x.c)
    x["expense"] = x.e0 - x.e
    if not x[DRIVERS].sum(axis=1).eq(x.profit - x.profit0).all():
        raise ValueError("Stop release: bridge mismatch")
    return x


def predict(monthly):
    y = monthly.sort_index()
    pred = pd.DataFrame({"actual": y, "last": y.shift(), "seasonal": y.shift(12)})
    # At t only the trailing 12 months and the 12 preceding them are known.
    trailing = y.shift().rolling(12).sum()
    pred["growth"] = pred.seasonal * trailing / trailing.shift(12)
    return pred


def run(out=ROOT / "outputs" / "retail"):
    raw, fix, ledger = exports()
    x = close(raw, fix, ledger)
    fy = x[x.month.str.startswith("2025")]
    bridge = fy.groupby(["branch", "category"])[DRIVERS].sum() / 100
    bridge["gap"] = bridge.sum(axis=1)
    y = x.groupby("month").sales.sum() / 100
    fc = predict(y)
    methods = ["last", "seasonal", "growth"]
    errors = fc[methods].sub(y, axis=0).abs()
    scores = (
        errors.loc["2024-01":].groupby(errors.loc["2024-01":].index.str[:4]).mean().T
    )
    model = scores["2024"].idxmin()
    jan = predict(pd.concat([y, pd.Series([np.nan], index=["2026-01"])])).iloc[-1][
        model
    ]
    scenario = []
    for price, units in [(1, 1), (1.02, 0.99), (1.02, 0.95), (1.02, 0.9)]:
        profit = (fy.q * units * (fy.p * price - fy.c) - fy.e).sum() / 100
        scenario.append([price, units, profit, profit - fy.profit.sum() / 100])
    cases = pd.DataFrame(
        scenario, columns=["price_factor", "units_factor", "profit_usd", "delta_usd"]
    )
    out.mkdir(parents=True, exist_ok=True)
    for name, df in [
        ("source_cents", raw),
        ("ticket_cents", fix),
        ("ledger_cents", ledger),
        ("clean_cents", x),
        ("drivers_usd", bridge.reset_index()),
        ("forecast_usd", fc.reset_index()),
        ("scenarios_usd", cases),
    ]:
        df.round(2).to_csv(out / (name + ".csv"), index=False)
    driver = bridge[DRIVERS].sum().idxmin()
    memo = (
        f"""# Retail review · independent simulation · FY2025

**Request** — Ask Purchasing to verify food invoice rates before approving a blanket price change.

Sales finished USD {(fy.sales - fy.sales0).sum() / 100:+,.2f} versus budget. Operating profit reached USD {fy.profit.sum() / 100:,.2f} versus USD {fy.profit0.sum() / 100:,.2f} planned (USD {bridge.gap.sum():+,.2f}).

| Profit effect | USD |
| --- | ---: |
"""
        + "".join(
            f"| {k.replace('_', ' ')} | {bridge[k].sum():+,.2f} |\n" for k in DRIVERS
        )
        + f"""
The largest adverse effect was {driver.replace("_", " ")}. Food alone contributed USD {bridge.xs("Food", level="category").unit_cost.sum():+,.2f} of unit-cost impact. The product mix within Food could also change its average cost.

At a 2% price increase with 5% lower units, annual profit changes by USD {cases.iloc[2].delta_usd:+,.2f}. Demand response is assumed. Ask Sales for a matched-store pilot and stop if contribution falls.

January 2026 revenue planning estimate is USD {jan:,.2f} using {model}, selected on 2024. Rolling one-month 2025 MAE is USD {scores.loc[model, "2025"]:,.2f}. Revisit after January close.

**Review trail** — 433 input rows, one exact retry, one cost restored under FIN-041, 432 keys tied to 48 synthetic ledger controls. The controls share the simulated source. The model tests processing and cannot independently audit transactions.
"""
    )
    (out / "manager_brief.md").write_text(memo)
    return memo


if __name__ == "__main__":
    print(run())
