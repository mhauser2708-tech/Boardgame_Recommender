import sqlite3
from pathlib import Path

import pytest

from boardgame_recommender.db import get_connection

SCHEMA_PATH = Path(__file__).parent.parent / "sql" / "schema.sql"


def test_foreign_keys_are_enforced(tmp_path):
    db_path = tmp_path / "test.db"

    setup_conn = sqlite3.connect(db_path)
    setup_conn.executescript(SCHEMA_PATH.read_text())
    setup_conn.close()

    conn = get_connection(db_path)

    cursor = conn.execute("INSERT INTO users (username_hash) VALUES (?)", ("test-hash",))
    user_id = cursor.lastrowid

    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO user_ratings (user_id, game_id, rating) VALUES (?, ?, ?)",
            (user_id, 999999, 8.0),
        )

    conn.close()
