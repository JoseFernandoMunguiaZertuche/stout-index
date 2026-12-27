"""load_mappings validates entries and merges over DEFAULT_MAPPINGS."""

import json
from pathlib import Path

from sync_vulns import DEFAULT_MAPPINGS, load_mappings


def test_example_mappings_load():
    path = Path(__file__).resolve().parents[1] / "formula_ecosystems.example.json"
    mappings = load_mappings(path)
    for formula in ("my-formula", "another-tool"):
        assert formula in mappings


def test_bad_entries_are_skipped(tmp_path, caplog):
    path = tmp_path / "mappings.json"
    path.write_text(
        json.dumps(
            {
                "good": {"ecosystem": "PyPI", "package": "pkg"},
                "missing-package": {"ecosystem": "PyPI"},
                "bad-ecosystem": {"ecosystem": "NotReal", "package": "x"},
                "override": {"ecosystem": "npm", "package": "override-pkg"},
            }
        )
    )
    mappings = load_mappings(path)
    assert mappings["good"] == ("PyPI", "pkg")
    assert mappings["override"] == ("npm", "override-pkg")
    assert "missing-package" not in mappings
    assert "bad-ecosystem" not in mappings
    assert "missing-package" in caplog.text
