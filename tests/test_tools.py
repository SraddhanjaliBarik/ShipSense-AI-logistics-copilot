import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "shipsense"))
import tools  # noqa: E402


def test_bad_state():
    with pytest.raises(ValueError):
        tools.delay_summary("2018-01-01", "2018-02-01", "SP'; DROP TABLE x;--")


def test_bad_range():
    with pytest.raises(ValueError):
        tools.delay_summary("2018-02-01", "2018-01-01")


def test_sp_march_2018():
    r = tools.delay_summary("2018-03-01", "2018-04-01", "SP")
    assert r["delivered"] == 2971
    assert r["late_rate_pct"] == 9.4


def test_compensation():
    assert tools.compensation_estimate(2, 100, "standard")["credit"] == 5.0
    assert tools.compensation_estimate(5, 100, "premium")["credit"] == 20.0
    assert tools.compensation_estimate(10, 5000, "premium")["credit"] == 100.0
    assert tools.compensation_estimate(0, 100)["credit"] == 0.0


def test_bad_compensation_input():
    with pytest.raises(ValueError):
        tools.compensation_estimate(5, 100, "vip")