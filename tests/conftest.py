import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from utils import data  # noqa: E402


@pytest.fixture(scope="session")
def raw() -> pd.DataFrame:
    return pd.read_csv(data.DATA_PATH)


@pytest.fixture(scope="session")
def reviews(raw) -> pd.DataFrame:
    return data.prepare(raw)
