"""Verify the supplied Telebirr snapshot offline, without running the analysis."""

import csv
import hashlib
import io
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV = "data/raw/telebirr.csv"
GUIDE = "docs/sources.md"
DIGESTS = {
    CSV: "633724476feacaad1d577aeb811df6536d5cacf3ad0244368ed16148b0970567",
    GUIDE: "d7019ff296950bff0a2a3c80fdbedcb0fcfee80595964ca37d29e97b1d2e3f12",
}
FIELDS = "period months provider country millions qualifier source_label split report source_url".split()


def validate_rows(data, guide):
    reader = csv.reader(io.StringIO(data, newline=""), strict=True)
    if next(reader, None) != FIELDS:
        raise ValueError("unexpected CSV header")
    rows = list(reader)
    if len(rows) != 11:
        raise ValueError("expected 11 observations")

    evidence = []
    for i, values in enumerate(rows):
        location = f"{CSV} row {i + 2}"
        if len(values) != len(FIELDS) or not all(v.strip() for v in values):
            raise ValueError(f"{location}: missing or extra fields")
        row = dict(zip(FIELDS, values))
        period = f"{2021 + i // 2}-" + ("12-31" if i % 2 else "06-30")
        expected = {
            "period": period,
            "months": str(i * 6),
            "provider": "telebirr",
            "country": "Ethiopia",
            "split": "train" if i < 8 else "test" if i < 10 else "context",
            "qualifier": "gt" if i in (0, 1, 2, 3, 7) else "reported",
        }
        for field, value in expected.items():
            if row[field] != value:
                raise ValueError(f"{location}: expected {field}={value}")
        try:
            count = Decimal(row["millions"])
        except InvalidOperation as exc:
            raise ValueError(f"{location}: invalid millions") from exc
        if not count.is_finite() or count <= 0:
            raise ValueError(f"{location}: expected finite positive millions")
        url = row["source_url"]
        if not url.startswith("https://www.ethiotelecom.et/") or any(c.isspace() for c in url):
            raise ValueError(f"{location}: invalid source_url")
        prefix = "&gt;" if row["qualifier"] == "gt" else ""
        evidence.append(
            f"| {period} | {row['months']} | {prefix}{row['millions']} | "
            f"{row['split']} | [{row['report']}]({url}) |"
        )
    if evidence != [line for line in guide.splitlines() if line.startswith("| 20")]:
        raise ValueError(f"{GUIDE}: evidence table differs from CSV")


def check_snapshot(root=ROOT):
    files = {name: (root / name).read_bytes() for name in DIGESTS}
    validate_rows(files[CSV].decode(), files[GUIDE].decode())
    for name, content in files.items():
        if hashlib.sha256(content).hexdigest() != DIGESTS[name]:
            raise ValueError(f"{name}: checksum mismatch against supplied original")


def main():
    try:
        check_snapshot()
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Evidence check failed: {exc}", file=sys.stderr)
        return 1
    print("Evidence verified: 8 training, 2 test, 1 context. Five lower bounds preserved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
