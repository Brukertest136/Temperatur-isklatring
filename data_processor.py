"""Organiserer Yr-data i en form som kan eksporteres til CSV."""

from __future__ import annotations

import pandas as pd


def build_dataframe(rows: list[dict[str, object]]) -> pd.DataFrame:
    """Lag en pandas DataFrame fra en liste med rader."""
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df = df.sort_values(["location_name", "altitude", "time"])
    df["time"] = pd.to_datetime(df["time"])
    df = df[["time", "location_name", "latitude", "longitude", "altitude", "temperature"]]
    return df


def prepare_for_excel(df: pd.DataFrame) -> pd.DataFrame:
    """Gjør DataFrame klar for Excel-eksport ved å fjerne tidssoner."""
    df_copy = df.copy()
    if "time" in df_copy.columns:
        # Konverter til tidssone-fri datetime
        df_copy["time"] = df_copy["time"].dt.tz_localize(None)
    return df_copy
