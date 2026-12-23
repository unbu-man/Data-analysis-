"""Finance transforms, checks and manager memo for the synthetic dataset."""
from pathlib import Path
import sys
import pandas as pd

HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE/"src"))
from generate_data import write

def analyze():
    actual,budget=write()
    key=["month","profit_center"]
    assert not actual.duplicated(key).any(), "Duplicate actual business key"
    assert not budget.duplicated(key).any(), "Duplicate budget business key"
    assert actual[["revenue","cogs","opex"]].notna().all().all()
    assert (actual[["revenue","cogs","opex"]] >= 0).all().all()
    result=actual.merge(budget,on=key,validate="one_to_one",indicator=True)
    assert (result["_merge"]=="both").all(), "Budget/actual mismatched keys"
    result=result.drop(columns="_merge")
    result["gross_profit"]=result.revenue-result.cogs
    result["gross_profit_budget"]=result.revenue_budget-result.cogs_budget
    result["operating_profit"]=result.gross_profit-result.opex
    result["operating_profit_budget"]=result.gross_profit_budget-result.opex_budget
    result["revenue_variance_fav"]=result.revenue-result.revenue_budget
    result["cogs_variance_fav"]=result.cogs_budget-result.cogs
    result["opex_variance_fav"]=result.opex_budget-result.opex
    result["operating_profit_variance"]=result.operating_profit-result.operating_profit_budget
    result["gross_margin_pct"]=100*result.gross_profit/result.revenue
    assert (result.revenue_variance_fav+result.cogs_variance_fav+result.opex_variance_fav-result.operating_profit_variance).abs().max()<0.01
    out=HERE/"outputs";out.mkdir(exist_ok=True)
    result.to_csv(out/"monthly_finance.csv",index=False)
    var_cols=key+["revenue_variance_fav","cogs_variance_fav","opex_variance_fav","operating_profit_variance"]
    result[var_cols].to_csv(out/"variance.csv",index=False)
    center=result.groupby("profit_center",as_index=False)[["revenue","cogs","opex","operating_profit","operating_profit_budget"]].sum()
    worst=result.loc[result.operating_profit_variance.idxmin()]
    memo=("# Management brief — synthetic financial case\n\n"
          "**Audience:** Finance Manager. **Period:** 2025 simulated.\n\n"
          f"- Total revenue: USD {result.revenue.sum():,.0f}.\n"
          f"- Total operating profit: USD {result.operating_profit.sum():,.0f}.\n"
          f"- Total favorable/(adverse) operating-profit variance: USD {result.operating_profit_variance.sum():,.0f}.\n"
          f"- Largest adverse monthly center: {worst.profit_center} in {worst.month}, USD {worst.operating_profit_variance:,.0f}.\n\n"
          "**Recommendation:** Investigate monthly cost ratio and procurement/production evidence; compare promotional discounts and COGS coding before attributing causation.\n\n"
          "**Owner:** Finance + Operations; **next step:** reconcile source with GL and verify supporting invoices.\n\n"
          "**Limitations:** Simulated records, no actual accounting sign-off, no real company result.\n")
    (out/"manager_brief.md").write_text(memo,encoding="utf-8")
    return result,center,memo
if __name__=="__main__":
    rows, centers, memo=analyze()
    print(centers.to_string(index=False));print(memo)
