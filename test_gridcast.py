import tempfile
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from engine import CASES, DATA, forecast
from uploads import parse


class Checks(unittest.TestCase):
    def test_cache(self):
        for case,(_,h) in CASES.items():
            for dip in (range(0,51,5) if case in ("fox","bull") else [0]):
                f=pd.read_json(DATA/f"{case}-{dip}.json")
                self.assertEqual(len(f),h)
                self.assertTrue(((f.P10<=f.P50)&(f.P50<=f.P90)).all())
                self.assertEqual(f.actual.count(),17 if case=="bull" else h)
                if case in ("fox","bull") and dip in (0,50):
                    ref={"fox":{0:224.8,50:79.7},"bull":{0:38.9,50:59.3}}
                    self.assertAlmostEqual((f.P50-f.actual).abs().mean(),ref[case][dip],delta=.15)

    def test_input(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"test.csv"
            f=pd.read_csv(DATA/"example.csv")
            for col,value in [("ds",f.ds.iloc[-2]),("available_at","2030-01-01"),("w_temp",np.nan),("is_holiday",2)]:
                bad=f.copy()
                bad.loc[len(bad)-1,col]=value
                bad.to_csv(p,index=False)
                with self.assertRaises(ValueError):
                    parse(p)
            f.loc[:6,"y"]=0
            f.to_csv(p,index=False)
            self.assertIn("near zero",parse(p)[2])

    def test_no_leakage(self):
        f,h,_=parse(DATA/"example.csv")
        f=f[["ds","y"]].copy()
        a=forecast(f,h)
        f.loc[len(f)-h:,"y"]=1e6
        b=forecast(f,h)
        np.testing.assert_allclose(a[["P10","P50","P90"]],b[["P10","P50","P90"]])
        self.assertNotEqual(a.actual.mean(),b.actual.mean())


if __name__=="__main__":
    unittest.main()
