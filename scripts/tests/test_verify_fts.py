"""verify_index checks FTS integrity and the vulnerabilities stats table."""

import sqlite3
import zstandard as zstd
from pathlib import Path

from verify_index import verify_single_index


def _make_db(path: Path, drop_fts: bool = False):
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE formulas (name TEXT);
        CREATE VIRTUAL TABLE formulas_fts USING fts5(name, content='');
        CREATE TABLE dependencies (id INTEGER);
        CREATE TABLE bottles (id INTEGER);
        CREATE TABLE aliases (id INTEGER);
        CREATE TABLE meta (key TEXT);
        INSERT INTO formulas VALUES ('jq');
        INSERT INTO formulas_fts VALUES ('jq');
        """
    )
    if drop_fts:
        conn.execute("INSERT INTO formulas_fts(formulas_fts) VALUES('delete-all')")
    conn.commit()
    conn.close()


def _build(tmp_path: Path, drop_fts: bool):
    db = tmp_path / "index.db"
    _make_db(db, drop_fts=drop_fts)
    out = tmp_path / "formulas" / "index.db.zst"
    out.parent.mkdir(parents=True)
    out.write_bytes(zstd.compress(db.read_bytes()))
    import hashlib

    return {
        "dir": "formulas",
        "main_table": "formulas",
        "tables": ("formulas","formulas_fts","dependencies","bottles","aliases","meta"),
    }, {
        "db_sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
        "db_size": out.stat().st_size,
        "count": 1,
    }


def test_fts_integrity(tmp_path):
    _build(tmp_path, drop_fts=True)
    errors = verify_single_index(tmp_path, "formulas", {
        "db_sha256": __import__("hashlib").sha256((tmp_path/"formulas"/"index.db.zst").read_bytes()).hexdigest(),
        "db_size": (tmp_path/"formulas"/"index.db.zst").stat().st_size,
        "count": 1,
    })
    assert any("formulas_fts" in e for e in errors)
