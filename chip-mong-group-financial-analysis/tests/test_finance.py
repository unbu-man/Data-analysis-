import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from generate_data import build
from analyze import analyze

def test_deterministic_and_reconciles():
    a,b=build(); x,y=build()
    assert a.equals(x) and b.equals(y)
    result,_,_=analyze()
    assert len(result)==36
    assert abs(result.operating_profit.sum()-(result.revenue.sum()-result.cogs.sum()-result.opex.sum())) < .01
    assert abs((result.revenue_variance_fav+result.cogs_variance_fav+result.opex_variance_fav-result.operating_profit_variance)).max()<.01
