from pathlib import Path
import numpy as np
import pandas as pd


def parse(path):
    if not path or Path(path).stat().st_size > 5_000_000:
        raise ValueError("Choose a CSV smaller than 5 MB.")
    f = pd.read_csv(path, nrows=50001)
    if not {"ds","y"} <= set(f) or len(f)>50000 or len(f.columns)>32:
        raise ValueError("Use ds and y headers, up to 50,000 rows and 32 columns.")
    f.ds = pd.to_datetime(f.ds,format="ISO8601",utc=True).dt.tz_localize(None)
    if f.ds.isna().any() or not f.ds.diff().iloc[1:].eq(pd.Timedelta(hours=1)).all():
        raise ValueError("Use ordered, unique timestamps one hour apart.")
    weather = [c for c in f if c.startswith("w_")]
    for c in ["y",*weather,"is_holiday","actual","filled"]:
        if c in f:
            f[c] = pd.to_numeric(f[c],errors="raise").astype(float)
            if np.isinf(f[c]).any():
                raise ValueError("Use finite numbers.")
    cut = f.y.last_valid_index()
    if cut is None or cut<167 or not 1<=len(f)-cut-1<=168:
        raise ValueError("Provide at least 168 history rows and 1–168 trailing blank y rows.")
    cut += 1
    if "available_at" in f:
        t = pd.to_datetime(f.available_at,utc=True,format="ISO8601").dt.tz_localize(None)
        if t.isna().any() or (t>=f.ds.iloc[cut]).any():
            raise ValueError("Every available_at must precede the forecast start.")
    if "is_holiday" in f and not f.is_holiday.isin([0,1]).all():
        raise ValueError("Use 0 or 1 for every holiday flag.")
    if f[weather].iloc[cut:].isna().any().any() or f[weather].iloc[max(0,cut-1344):cut].isna().all().any():
        raise ValueError("Include weather in history and every forecast row, or remove weather columns.")
    hist=f.y.iloc[max(0,cut-1344):cut]
    if hist.count()<24:
        raise ValueError("Include at least 24 measured values in recent history.")
    note=f"{len(hist)} history hours · {hist.isna().sum()} missing · {len(f)-cut} forecast hours"
    if (hist.abs()<=hist.abs().median()*.05).rolling(6).sum().eq(6).any():
        note+=" · Check meter: six or more consecutive readings near zero."
    if "actual" in f:
        f.loc[cut:,"y"]=f.actual.iloc[cut:]
    return f.iloc[max(0,cut-1344):].reset_index(drop=True), len(f)-cut, note
