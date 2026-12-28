import json
from datetime import date

import quota_watch


def test_days_left():
    grant = {"expires": "2027-03-28"}
    assert quota_watch.days_left(grant, today=date(2027, 3, 14)) == 14


def test_round_trip(tmp_path):
    path = str(tmp_path / "ledger.json")
    grants = [{"name": "Runta", "amount": 50, "unit": "USD",
               "expires": "2027-03-28", "note": ""}]
    quota_watch.save(path, grants)
    assert quota_watch.load(path) == grants
    assert json.load(open(path))[0]["name"] == "Runta"


def test_load_missing(tmp_path):
    assert quota_watch.load(str(tmp_path / "nope.json")) == []
