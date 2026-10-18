"""CSV extraction."""

from pathlib import Path

import pandas as pd


def extract(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path, dtype=str, encoding="utf-8-sig")
    return frame.astype(object).where(pd.notna(frame), None)