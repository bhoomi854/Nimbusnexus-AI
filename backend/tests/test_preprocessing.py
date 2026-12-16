import pandas as pd
from app.services.preprocessing import clean
from app.utils.constants import SOURCE


def test_gaps():
    data = pd.DataFrame(
        [["2016-01-01T01:00", 21, 101, None, 0, 1010]] * 2 + [["bad", 1, 2, 3, 4, 5]],
        columns=["time", *SOURCE],
    )
    df, s = clean(data, "2016-01-01", "2016-01-01")
    assert s["missing_hours"] == 23 and s["rejected"] == 2
    assert df.humidity.isna().all() and df.precipitation.isna().all()
