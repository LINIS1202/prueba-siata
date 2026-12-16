import unittest
import numpy as np
import pandas as pd
from src.quality import qc, hourly, gap_runs, circular_mean,score_flags
from src.forecast import features

class Checks(unittest.TestCase):
    def test_rain_missing_is_not_zero(self):
        idx=pd.date_range("2026-01-01",periods=60,freq="min")
        a=pd.Series([0.]*59+[-999.],index=idx)
        y,flags=qc(a,"p1",pd.DataFrame(dict(p1=a,p2=a)))
        self.assertEqual(flags.CENTINELA.sum(),1)
        self.assertTrue(pd.isna(hourly(y,"p1").iloc[0]))
        self.assertEqual(hourly(a.replace(-999.,0.),"p1").iloc[0],0)
    def test_physical_and_consistency(self):
        a=pd.Series([0.,100.,101.])
        self.assertEqual(qc(a,"h",pd.DataFrame())[1].RANGO.tolist(),[False,False,True])
        d=pd.DataFrame(dict(vv=[2.,2.],vv_max=[1.,2.]))
        self.assertEqual(qc(d.vv,"vv",d)[1].COHERENCIA.tolist(),[True,False])
    def test_gap_and_circular(self):
        s=pd.Series([False,True,True,False,True])
        self.assertEqual(gap_runs(s),[(1,2,2),(4,4,1)])
        self.assertLess(abs((circular_mean(pd.Series([359,1]))+180)%360-180),1e-8)
    def test_no_current_or_future_target(self):
        y=pd.Series(np.arange(200,dtype=float),index=pd.date_range("2026-01-01",periods=200,freq="h"))
        ref=features(y)
        y.iloc[100:]=-999
        pd.testing.assert_series_equal(ref.iloc[100],features(y).iloc[100])
    def test_precision_zero_denominator(self):
        z=pd.Series([False,False]);w=pd.Series([True,False]); e=pd.Series([True,True])
        self.assertIsNone(score_flags(z,w,e)["precision"])
        self.assertEqual(score_flags(z,w,e)["recall"],0)

if __name__=="__main__": unittest.main()
