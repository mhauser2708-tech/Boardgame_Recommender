import sqlite3
import pytest
from boardgame_recommender.db import (
    get_connection,
    get_saved_game_ids,
    init_db,
    save_categories,
    save_game,
    save_mechanics,
)


@pytest.fixture
def db_conn(tmp_path):
    db_path = tmp_path / "test.db"
    init_db(db_path)
    conn = get_connection(db_path)
    yield conn
    conn.close()


def test_foreign_keys_are_enforced(db_conn):
    cursor = db_conn.execute("INSERT INTO users (username_hash) VALUES (?)", ("test-hash",))
    user_id = cursor.lastrowid

    with pytest.raises(sqlite3.IntegrityError):
        db_conn.execute(
            "INSERT INTO user_ratings (user_id, game_id, rating) VALUES (?, ?, ?)",
            (user_id, 999999, 8.0),
        )

    

def test_save_game_updates_existing_game(db_conn):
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
    save_game(db_conn, game_data)
    game_data["name"] = "Renamed Game"
    save_game(db_conn, game_data)

    count = db_conn.execute("SELECT COUNT(*) FROM games").fetchone()[0]
    assert count == 1

    name = db_conn.execute("SELECT name FROM games WHERE game_id = ?", (1,)).fetchone()[0]
    assert name == "Renamed Game"


def make_game(game_id: int) -> dict:
    """Return a minimal game dict that satisfies the games table."""
    return {
        "game_id": game_id,
        "name": f"Game {game_id}",
        "game_type": "boardgame",
        "min_players": None,
        "max_players": None,
        "bayes_average": None,
        "year_published": None,
        "playing_time": None,
        "min_playtime": None,
        "max_playtime": None,
        "min_age": None,
        "average_weight": None,
        "average_rating": None,
        "users_rated": None,
        "image_url": None,
    }


DICE = {"id": 2072, "name": "Dice Rolling"}
HAND = {"id": 2040, "name": "Hand Management"}


def test_save_mechanics_saving_twice_creates_no_duplicates(db_conn):
    save_game(db_conn, make_game(1))
    save_mechanics(db_conn, 1, [DICE, HAND])
    save_mechanics(db_conn, 1, [DICE, HAND])

    links = db_conn.execute(
        "SELECT game_id, mechanic_id FROM game_mechanics ORDER BY mechanic_id"
    ).fetchall()
    assert links == [(1, 2040), (1, 2072)]

    count = db_conn.execute("SELECT COUNT(*) FROM mechanics").fetchone()[0]
    assert count == 2


def test_save_mechanics_duplicate_in_list_is_ignored(db_conn):
    save_game(db_conn, make_game(1))
    save_mechanics(db_conn, 1, [DICE, DICE])

    count = db_conn.execute("SELECT COUNT(*) FROM game_mechanics").fetchone()[0]
    assert count == 1


def test_save_mechanics_shared_mechanic_is_stored_once(db_conn):
    save_game(db_conn, make_game(1))
    save_game(db_conn, make_game(2))
    save_mechanics(db_conn, 1, [DICE])
    save_mechanics(db_conn, 2, [DICE])

    mechanic_count = db_conn.execute("SELECT COUNT(*) FROM mechanics").fetchone()[0]
    link_count = db_conn.execute("SELECT COUNT(*) FROM game_mechanics").fetchone()[0]
    assert mechanic_count == 1
    assert link_count == 2


def test_save_mechanics_removed_mechanic_is_unlinked(db_conn):
    save_game(db_conn, make_game(1))
    save_mechanics(db_conn, 1, [DICE, HAND])
    save_mechanics(db_conn, 1, [DICE])

    links = db_conn.execute("SELECT mechanic_id FROM game_mechanics").fetchall()
    assert links == [(2072,)]


def test_save_mechanics_requires_saved_game(db_conn):
    with pytest.raises(sqlite3.IntegrityError):
        save_mechanics(db_conn, 999, [DICE])


def test_save_categories_links_game(db_conn):
    save_game(db_conn, make_game(1))
    save_categories(db_conn, 1, [{"id": 1021, "name": "Economic"}])
    save_categories(db_conn, 1, [{"id": 1021, "name": "Economic"}])

    links = db_conn.execute("SELECT game_id, category_id FROM game_categories").fetchall()
    assert links == [(1, 1021)]


def test_init_db_can_run_twice(tmp_path):
    db_path = tmp_path / "test.db"
    init_db(db_path)
    init_db(db_path)

    conn = sqlite3.connect(db_path)
    tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    conn.close()
    assert {"games", "mechanics", "game_mechanics", "categories", "game_categories", "users", "user_ratings"} <= tables


def test_get_saved_game_ids(db_conn):
    assert get_saved_game_ids(db_conn) == set()

    save_game(db_conn, make_game(1))
    save_game(db_conn, make_game(2))
    assert get_saved_game_ids(db_conn) == {1, 2}
