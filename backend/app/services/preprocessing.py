import pandas as pd
import numpy as np
from app.utils.constants import IST, SOURCE, FIELDS


def clean(raw, start, end):
    df = raw[["time", *SOURCE]].copy()
    df.columns = ["timestamp", *FIELDS]
    df.timestamp = pd.to_datetime(df.timestamp, errors="coerce").dt.tz_localize(IST)
    expected = pd.date_range(str(start), str(end) + " 23:00", freq="h", tz=IST)
    df = (
        df[df.timestamp.isin(expected)]
        .drop_duplicates("timestamp", keep="last")
        .sort_values("timestamp")
    )
    for k, (low, high) in zip(
        FIELDS, [(-60, 65), (0, 100), (0, 1000), (0, 500), (500, 1100)]
    ):
        x = pd.to_numeric(df[k], errors="coerce").astype(float)
        df[k] = x.where(x.between(low, high), np.nan)
    return df, dict(
        expected=len(expected),
        accepted=len(df),
        rejected=len(raw) - len(df),
        missing_hours=len(expected) - len(df),
        nulls=df[FIELDS].isna().sum().to_dict(),
    )
