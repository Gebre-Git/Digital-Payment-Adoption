from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = pd.read_csv(ROOT / "data/raw/telebirr.csv", dtype=str)


def test_required_values():
    assert list(DATA) == (
        "period months provider country millions qualifier source_label split report source_url"
    ).split()
    assert not DATA.replace(r"^\s*$", pd.NA, regex=True).isna().any().any()
    assert pd.to_numeric(DATA.millions).between(0, float("inf"), inclusive="neither").all()


def test_chronology_and_split():
    dates = pd.to_datetime(DATA.period, format="%Y-%m-%d")
    assert len(dates) == 11 and dates.is_unique and dates.is_monotonic_increasing
    assert DATA.months.astype(int).tolist() == list(range(0, 61, 6))
    assert DATA.split.tolist() == ["train"] * 8 + ["test"] * 2 + ["context"]


def test_qualifiers():
    assert DATA.qualifier.value_counts().to_dict() == {"gt": 5, "reported": 6}


def test_source_records():
    guide = (ROOT / "docs/sources.md").read_text(encoding="utf-8").splitlines()
    for row in DATA.itertuples():
        url = urlsplit(row.source_url)
        assert url.scheme == "https" and url.netloc == "www.ethiotelecom.et"
        assert url.path.strip("/") and not any(c.isspace() for c in row.source_url)
        prefix = "&gt;" if row.qualifier == "gt" else ""
        assert (
            f"| {row.period} | {row.months} | {prefix}{row.millions} | "
            f"{row.split} | [{row.report}]({row.source_url}) |"
        ) in guide
