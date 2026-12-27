"""Deprecation/disable details are carried into the index."""

from sync import transform_formula
from sync_casks import transform_cask


def test_formula_deprecation_details():
    out = transform_formula(
        {
            "name": "oldpkg",
            "deprecated": True,
            "deprecation_date": "2024-01-01",
            "deprecation_reason": "renamed",
            "deprecation_replacement_formula": "newpkg",
            "versions": {"stable": "1.0"},
        }
    )
    assert out["flags"]["deprecated_reason"] == "renamed"
    assert out["flags"]["deprecated_replacement_formula"] == "newpkg"
    assert out["flags"]["disabled_reason"] is None


def test_cask_disable_details():
    out = transform_cask({"token": "old", "disabled": True, "disable_reason": "broken"})
    assert out["disabled_reason"] == "broken"
    assert out["deprecated_reason"] is None
