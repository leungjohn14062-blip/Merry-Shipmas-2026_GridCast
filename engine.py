"""Hourly replay with a strict boundary between history, covariates and scoring."""
from functools import lru_cache
import json
import os
from pathlib import Path
from threading import Lock

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
LOCK = Lock()
CASES = {"fox": ("2017-11-24",24), "bull": ("2017-11-24",24),
         "peacock": ("2017-07-11",24), "pjm": ("2017-12-27",48)}


@lru_cache(maxsize=1)
def model():
    import torch
    from chronos import Chronos3Pipeline
    torch.set_num_threads(2)
    return Chronos3Pipeline.from_pretrained(os.getenv("GRIDCAST_MODEL","amazon/chronos-3-mini"), device_map="cpu")


def intervention(pipe, ctx, fut, dip):
    from chronos.chronos3.text import Translator
    day = fut.timestamp.iloc[0].strftime("%Y-%m-%d")
    class Manual(Translator):
        def _complete(self, system, user, tool):
            statement = dict(sentence="a temporary negative level shift, occurring at 0 steps into the forecast window, "
                             "returning to the previous baseline 24 steps into the forecast window, "
                             f"with a height about {dip}% of its recent level.",
                             type="level_shift", direction="down", source="text", confidence="high",
                             anchor=dict(kind="span", episodes=[dict(start_step=0, end_step=23, start_date=day, end_date=day)]))
            return dict(per_variate=[dict(variate="target", statements=[statement])], unplaced_events=[])
    return Manual(context_length=pipe.model_context_length,max_workers=1).translate_df(
        ctx,"closure",prediction_length=24,future_df=fut,strict=True)


def forecast(frame, horizon, dip=0):
    cut = len(frame)-horizon
    cov = [c for c in frame if c.startswith("w_") or c=="is_holiday"]
    df = frame[["ds"]+cov].rename(columns={"ds":"timestamp"}).assign(item_id="load")
    ctx, fut = df.iloc[:cut].copy(), df.iloc[cut:].copy()
    ctx["target"] = frame.y.iloc[:cut].to_numpy(float)
    with LOCK:
        pipe = model()
        hint = intervention(pipe,ctx,fut,int(dip)) if dip else None
        pred = pipe.predict_df(ctx, future_df=fut if cov else None, prediction_length=horizon,
                               quantile_levels=[.1,.5,.9],cross_learning=False,text=hint).sort_values("timestamp")
    result = pd.DataFrame({"ds":fut.timestamp.to_numpy()})
    for k in ["0.1","0.5","0.9"]:
        result["P"+str(round(float(k)*100))] = pred[k].to_numpy()
    if not np.isfinite(result.iloc[:,1:]).all().all():
        raise ValueError("Incomplete forecast. Check your history.")
    result["actual"] = frame.y.iloc[cut:].to_numpy()
    result["week"] = frame.y.shift(168).iloc[cut:].to_numpy()
    return result


def replay(case, dip=0):
    return forecast(pd.read_csv(DATA/f"{case}.csv",parse_dates=["ds"]), CASES[case][1],dip)


def build():
    for case in CASES:
        for dip in (range(0,51,5) if case in ("fox","bull") else [0]):
            out = replay(case,dip)
            print(case,dip,abs(out.P50-out.actual).mean(),flush=True)
            out.to_json(DATA/f"{case}-{dip}.json",orient="records",date_format="iso",double_precision=5)


if __name__=="__main__":
    build()
