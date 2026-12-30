import sqlite3
from pathlib import Path

SCHEMA_PATH = Path(__file__).resolve().parents[2] / "sql" / "schema.sql"



def init_db(db_path: Path) -> None:
    """Create all tables from sql/schema.sql. Safe to run on an existing database."""
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA_PATH.read_text())
    conn.close()


def get_connection(db_path: Path) -> sqlite3.Connection:
    """Open a SQLite connection with foreign key enforcement enabled."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def save_game(conn: sqlite3.Connection, game: dict) -> None:
    """Insert a game or update it if it already exists."""
    conn.execute(
        """
        INSERT INTO games (game_id, name, game_type, min_players, max_players, bayes_average, year_published, playing_time, min_playtime, max_playtime, min_age, average_weight, average_rating, users_rated, image_url) 
        VALUES (:game_id, :name, :game_type, :min_players, :max_players, :bayes_average, :year_published, :playing_time, :min_playtime, :max_playtime, :min_age, :average_weight, :average_rating, :users_rated, :image_url)
        ON CONFLICT(game_id) DO UPDATE SET
        name=excluded.name,
        game_type=excluded.game_type,
        min_players=excluded.min_players,
        max_players=excluded.max_players,
        bayes_average=excluded.bayes_average,
        year_published=excluded.year_published,
        playing_time=excluded.playing_time,
        min_playtime=excluded.min_playtime,
        max_playtime=excluded.max_playtime,
        min_age=excluded.min_age,
        average_weight=excluded.average_weight,
        average_rating=excluded.average_rating,
        users_rated=excluded.users_rated,
        image_url=excluded.image_url,
        ingested_at=CURRENT_TIMESTAMP
        """,
        game
    )


def save_mechanics(conn: sqlite3.Connection, game_id: int, mechanics: list[dict]) -> None:
    """Save mechanics and link them to the game.

    The game must already be saved (foreign key). Existing links of the game
    are replaced, so a mechanic that BGG removed from the game is unlinked too.
    """
    conn.execute("DELETE FROM game_mechanics WHERE game_id = ?", (game_id,))
    for mechanic in mechanics:
        conn.execute(
            """
            INSERT INTO mechanics (mechanic_id, mechanic_name)
            VALUES (?, ?)
            ON CONFLICT(mechanic_id) DO UPDATE SET
                mechanic_name = excluded.mechanic_name
            """,
            (mechanic["id"], mechanic["name"]),
        )
        conn.execute(
            """
            INSERT INTO game_mechanics (game_id, mechanic_id)
            VALUES (?, ?)
            ON CONFLICT DO NOTHING
            """,
            (game_id, mechanic["id"]),
        )


def save_categories(conn: sqlite3.Connection, game_id: int, categories: list[dict]) -> None:
    """Save categories and link them to the game.

    Works like save_mechanics, for the categories and game_categories tables.
    """
    conn.execute("DELETE FROM game_categories WHERE game_id = ?", (game_id,))
    for category in categories:
        conn.execute(
            """
            INSERT INTO categories (category_id, category_name)
            VALUES (?, ?)
            ON CONFLICT(category_id) DO UPDATE SET
                category_name = excluded.category_name
            """,
            (category["id"], category["name"]),
        )
        conn.execute(
            """
            INSERT INTO game_categories (game_id, category_id)
            VALUES (?, ?)
            ON CONFLICT DO NOTHING
            """,
            (game_id, category["id"]),
        )


def get_saved_game_ids(conn: sqlite3.Connection) -> set[int]:
    """Return the IDs of all games that are already in the database."""
    rows = conn.execute("SELECT game_id FROM games").fetchall()
    return {row[0] for row in rows}
