import csv
import io
import shutil

import pytest

from src import check_evidence as evidence


def test_supplied_snapshot(capsys):
    assert evidence.main() == 0
    assert "8 training, 2 test, 1 context" in capsys.readouterr().out


@pytest.fixture
def snapshot(tmp_path):
    for name in evidence.DIGESTS:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(evidence.ROOT / name, target)
    return tmp_path


@pytest.mark.parametrize("name", evidence.DIGESTS)
def test_unrecorded_byte_changes(snapshot, name):
    path = snapshot / name
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    with pytest.raises(ValueError, match="checksum mismatch"):
        evidence.check_snapshot(snapshot)


@pytest.mark.parametrize(("index", "field", "value"), [
    (1, "period", "2021-06-30"),
    (4, "months", "25"),
    (7, "qualifier", "reported"),
    (8, "split", "train"),
    (9, "split", "context"),
    (10, "split", "test"),
    (0, "provider", "other"),
    (0, "country", "other"),
    (0, "millions", "NaN"),
    (0, "millions", "inf"),
    (0, "millions", "0"),
    (0, "millions", "unknown"),
    (0, "source_url", "https://www.ethiotelecom.et.example.org/report"),
])
def test_invalid_observation(snapshot, index, field, value):
    path = snapshot / evidence.CSV
    rows = list(csv.reader(io.StringIO(path.read_text())))
    rows[index + 1][rows[0].index(field)] = value
    with path.open("w", newline="") as stream:
        csv.writer(stream).writerows(rows)
    with pytest.raises(ValueError, match=rf"row {index + 2}: .*{field}"):
        evidence.check_snapshot(snapshot)


def test_guide_disagrees(snapshot):
    path = snapshot / evidence.GUIDE
    path.write_text(path.read_text().replace("&gt;6.58", "6.58"))
    with pytest.raises(ValueError, match="evidence table"):
        evidence.check_snapshot(snapshot)


def test_missing_file_returns_failure(snapshot, monkeypatch, capsys):
    (snapshot / evidence.CSV).unlink()
    check = evidence.check_snapshot
    monkeypatch.setattr(evidence, "check_snapshot", lambda: check(snapshot))
    assert evidence.main() == 1
    assert evidence.CSV in capsys.readouterr().err
