"""Proves the checker finds the flaw, and that the fix removes it."""
from checker import check


def test_vulnerable_app_is_unsafe():
    assert [result for _, _, result in check("vulnerable_app")] == ["UNSAFE"] * 3


def test_fixed_app_is_safe():
    assert [result for _, _, result in check("fixed_app")] == ["SAFE"] * 3