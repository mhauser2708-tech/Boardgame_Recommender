import sqlite3
from pathlib import Path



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
    
    