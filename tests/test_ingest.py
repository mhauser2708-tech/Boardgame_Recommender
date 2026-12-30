import pytest

from boardgame_recommender import ingest
from boardgame_recommender.db import get_connection, get_saved_game_ids, init_db, save_game


@pytest.fixture
def db_conn(tmp_path):
    db_path = tmp_path / "test.db"
    init_db(db_path)
    conn = get_connection(db_path)
    yield conn
    conn.close()


def make_game(game_id: int) -> dict:
    game = {key: None for key in (
        "min_players", "max_players", "bayes_average", "year_published", "playing_time",
        "min_playtime", "max_playtime", "min_age", "average_weight", "average_rating",
        "users_rated", "image_url",
    )}
    game.update({"game_id": game_id, "name": f"Game {game_id}", "game_type": "boardgame"})
    return game


def fake_ingest_game(conn, game_id, token):
    """Stand-in for ingest_game: saves the game without contacting BGG."""
    if game_id == 666:
        raise RuntimeError("BGG is down")
    if game_id == 404:
        return False
    save_game(conn, make_game(game_id))
    conn.commit()
    return True


def test_ingest_games_continues_after_failure(db_conn, monkeypatch):
    monkeypatch.setattr(ingest, "ingest_game", fake_ingest_game)

    failed = ingest.ingest_games(db_conn, [1, 666, 404, 2], token="x", pause=0)

    assert failed == [666]
    assert get_saved_game_ids(db_conn) == {1, 2}


def test_ingest_games_skips_saved_games(db_conn, monkeypatch):
    calls = []

    def counting_ingest_game(conn, game_id, token):
        calls.append(game_id)
        return fake_ingest_game(conn, game_id, token)

    save_game(db_conn, make_game(1))
    db_conn.commit()
    monkeypatch.setattr(ingest, "ingest_game", counting_ingest_game)

    ingest.ingest_games(db_conn, [1, 2], token="x", pause=0)

    assert calls == [2]


def test_ingest_games_rolls_back_half_saved_game(db_conn, monkeypatch):
    def half_saving_ingest_game(conn, game_id, token):
        save_game(conn, make_game(game_id))
        raise RuntimeError("broke after saving the game row")

    monkeypatch.setattr(ingest, "ingest_game", half_saving_ingest_game)

    ingest.ingest_games(db_conn, [7], token="x", pause=0)

    assert get_saved_game_ids(db_conn) == set()
