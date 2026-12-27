import sqlite3
from pathlib import Path
import pytest
from boardgame_recommender.db import get_connection, save_game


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

def test_save_game_updates_existing_game(tmp_path):
    db_path = tmp_path / "test.db"

    setup_conn = sqlite3.connect(db_path)
    setup_conn.executescript(SCHEMA_PATH.read_text())
    setup_conn.close()

    conn = get_connection(db_path)

    game_data = {
        "game_id": 1,
        "name": "Test Game",
        "game_type": "boardgame",
        "min_players": 2,
        "max_players": 4,
        "bayes_average": 7.5,
        "year_published": 2020,
        "playing_time": 60,
        "min_playtime": 30,
        "max_playtime": 90,
        "min_age": 12,
        "average_weight": 2.5,
        "average_rating": 7.0,
        "users_rated": 1000,
        "image_url": "http://example.com/image.jpg",
    }
    save_game(conn, game_data)
    game_data["name"] = "Renamed Game"
    save_game(conn, game_data)

    count = conn.execute("SELECT COUNT(*) FROM games").fetchone()[0]
    assert count == 1

    name = conn.execute("SELECT name FROM games WHERE game_id = ?", (1,)).fetchone()[0]
    assert name == "Renamed Game"

    conn.close()
