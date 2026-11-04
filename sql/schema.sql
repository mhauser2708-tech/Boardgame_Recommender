PRAGMA foreign_keys = ON;

-- Spiele: game_id ist die BGG-ID und muss explizit gesetzt werden
CREATE TABLE IF NOT EXISTS games (
    game_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    year_published INTEGER,
    min_players INTEGER,
    max_players INTEGER,
    playing_time INTEGER,
    min_playtime INTEGER,
    max_playtime INTEGER,
    min_age INTEGER,
    average_weight REAL,
    average_rating REAL,
    bayes_average REAL,
    users_rated INTEGER,
    image_url TEXT,
    game_type TEXT DEFAULT 'boardgame',
    ingested_at TEXT DEFAULT CURRENT_TIMESTAMP,

    CHECK (min_players IS NULL OR min_players >= 1),
    CHECK (max_players IS NULL OR max_players >= 1),
    CHECK (min_players IS NULL OR max_players IS NULL OR min_players <= max_players),
    CHECK (average_weight IS NULL OR average_weight BETWEEN 1 AND 5),
    CHECK (average_rating IS NULL OR average_rating BETWEEN 1 AND 10),
    CHECK (bayes_average IS NULL OR bayes_average BETWEEN 1 AND 10),
    CHECK (game_type IN ('boardgame', 'boardgameexpansion', 'other'))
) WITHOUT ROWID;

-- Mechaniken: mechanic_id ist die BGG-ID
CREATE TABLE IF NOT EXISTS mechanics (
    mechanic_id INTEGER PRIMARY KEY,
    mechanic_name TEXT NOT NULL UNIQUE
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS game_mechanics (
    game_id INTEGER NOT NULL,
    mechanic_id INTEGER NOT NULL,
    PRIMARY KEY (game_id, mechanic_id),
    FOREIGN KEY (game_id) REFERENCES games(game_id) ON DELETE CASCADE,
    FOREIGN KEY (mechanic_id) REFERENCES mechanics(mechanic_id) ON DELETE RESTRICT
);

-- Kategorien: category_id ist die BGG-ID
CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY,
    category_name TEXT NOT NULL UNIQUE
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS game_categories (
    game_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    PRIMARY KEY (game_id, category_id),
    FOREIGN KEY (game_id) REFERENCES games(game_id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE RESTRICT
);

-- Nutzer: user_id wird intern vergeben, username_hash = HMAC-SHA256
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username_hash TEXT NOT NULL UNIQUE,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS user_ratings (
    user_id INTEGER NOT NULL,
    game_id INTEGER NOT NULL,
    rating REAL,
    num_plays INTEGER,
    fetched_at TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, game_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (game_id) REFERENCES games(game_id) ON DELETE CASCADE,
    CHECK (rating IS NULL OR rating BETWEEN 1 AND 10),
    CHECK (num_plays IS NULL OR num_plays >= 0)
);

CREATE INDEX IF NOT EXISTS idx_games_bayes_average ON games(bayes_average DESC);
CREATE INDEX IF NOT EXISTS idx_games_max_playtime ON games(max_playtime);
CREATE INDEX IF NOT EXISTS idx_user_ratings_game ON user_ratings(game_id);
