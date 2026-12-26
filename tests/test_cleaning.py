import pandas as pd
from src.cleaning import parse_timestamp_to_ist, normalize_city

def test_utc_timestamp_converts_to_ist():
    assert parse_timestamp_to_ist("2026-08-03T00:00:00Z") == pd.Timestamp("2026-08-03 05:30:00")

def test_naive_timestamp_is_treated_as_ist():
    assert parse_timestamp_to_ist("2026-08-03 08:15:00") == pd.Timestamp("2026-08-03 08:15:00")

def test_city_spellings_are_normalized():
    result = normalize_city(pd.Series(["Bombay", "BLR", "Gurgaon", "Hyd"]))
    assert result.tolist() == ["Mumbai", "Bengaluru", "Gurugram", "Hyderabad"]
