import hashlib
import unittest
from pathlib import Path
import pandas as pd
from services.investment_engine import load_dataset,sip_future_value,lump_sum_future_value,goal_monthly_contribution,recommend_investments,calculate_risk_profile
from config.settings import DATASET_PATH

class InvestmentEngineTests(unittest.TestCase):
    def test_original_dataset_integrity(self):
        raw=DATASET_PATH.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),"9971e604a483b7f278b63883a4841c94aca994ac1f16044f275540b401855876")
        df=load_dataset()
        self.assertEqual(df.shape,(194,27))
        self.assertEqual(len([c for c in df.columns if not c.startswith("_")]),26)
    def test_sip_zero_rate(self): self.assertAlmostEqual(sip_future_value(1000,0,1),12000)
    def test_lump_sum_zero_rate(self): self.assertAlmostEqual(lump_sum_future_value(10000,0,2),10000)
    def test_goal_zero_rate(self): self.assertAlmostEqual(goal_monthly_contribution(12000,0,1),1000)
    def test_invalid_values(self):
        for fn,args in [(sip_future_value,(-1,5,1)),(lump_sum_future_value,(1,float('nan'),1)),(goal_monthly_contribution,(1,5,0))]:
            with self.assertRaises(ValueError):fn(*args)
    def test_recommendation_does_not_mutate_input(self):
        df=pd.DataFrame({"Investment Name":["A","B"],"Minimum Investment":["100","1000"],"Risk Level":["Low","High"],"Investment Horizon":["Short Term","Long Term"],"Suitable For":["Capital preservation","Growth"]})
        before=df.copy(deep=True); result=recommend_investments(df,500,"Conservative","Short Term","Capital preservation")
        self.assertEqual(result.iloc[0]["Investment Name"],"A"); pd.testing.assert_frame_equal(df,before)
    def test_risk_profile_bounds(self):
        score,profile=calculate_risk_profile({"loss_reaction":"sell","horizon":"under_1","experience":"beginner","goal":"preserve","volatility":"not_comfortable"})
        self.assertEqual((score,profile),(0,"Conservative"))

if __name__=="__main__":unittest.main()
