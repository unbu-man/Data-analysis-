"""Create reproducible fictional monthly finance actuals and budget. No real employer data."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def build(seed=21):
    rng = np.random.default_rng(seed)
    months = pd.date_range("2025-01-01", periods=12, freq="MS")
    centers = ["Retail", "Distribution", "Manufacturing"]
    actual, budget = [], []
    for i, m in enumerate(months):
        for j, center in enumerate(centers):
            base = [125000, 175000, 235000][j]
            trend = 1 + 0.012 * i
            seasonal = 1.08 if m.month in (11, 12) else 1
            b_rev = round(base * trend * seasonal, 2)
            b_cogs = round(b_rev * [0.67, 0.73, 0.78][j], 2)
            b_opex = round(base * [0.15, 0.11, 0.09][j], 2)
            rev = round(b_rev * rng.normal(1, 0.055), 2)
            cost_rate = b_cogs / b_rev + (
                0.045 if center == "Manufacturing" and m.month >= 9 else 0
            )
            cogs = round(rev * cost_rate * rng.normal(1, 0.025), 2)
            opex = round(b_opex * rng.normal(1.04, 0.06), 2)
            key = {"month": m.strftime("%Y-%m"), "profit_center": center}
            budget.append(
                {
                    **key,
                    "revenue_budget": b_rev,
                    "cogs_budget": b_cogs,
                    "opex_budget": b_opex,
                }
            )
            actual.append({**key, "revenue": rev, "cogs": cogs, "opex": opex})
    return pd.DataFrame(actual), pd.DataFrame(budget)


def write():
    actual, budget = build()
    out = ROOT / "data" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    actual.to_csv(out / "erp_actuals_simulated.csv", index=False)
    budget.to_csv(out / "approved_budget_simulated.csv", index=False)
    return actual, budget


if __name__ == "__main__":
    a, b = write()
    print(f"Generated {len(a)} actual and {len(b)} budget rows. SYNTHETIC ONLY.")
