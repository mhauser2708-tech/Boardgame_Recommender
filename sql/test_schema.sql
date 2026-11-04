-- SCHRITT 1: Fremdschlüssel für diese Verbindung aktivieren
PRAGMA foreign_keys = ON;

-- SCHRITT 2: Testdaten anlegen
INSERT INTO games (game_id, name, min_players, max_players, max_playtime, bayes_average)
VALUES (13, 'Catan', 3, 4, 120, 7.0);

INSERT INTO mechanics (mechanic_id, mechanic_name)
VALUES (2072, 'Dice Rolling');

INSERT INTO game_mechanics (game_id, mechanic_id)
VALUES (13, 2072);

-- SCHRITT 3: Ausgangszustand prüfen (ingested_at notieren!)
SELECT game_id, name, bayes_average, ingested_at FROM games;
SELECT * FROM game_mechanics;

-- >>> Jetzt mindestens 3 Sekunden warten <<<

-- SCHRITT 4: UPSERT – dasselbe Spiel mit neuem Namen
INSERT INTO games (game_id, name, min_players, max_players, max_playtime, bayes_average)
VALUES (13, 'Die Siedler von Catan', 3, 4, 120, 7.1)
ON CONFLICT (game_id) DO UPDATE SET
    name          = excluded.name,
    min_players   = excluded.min_players,
    max_players   = excluded.max_players,
    max_playtime  = excluded.max_playtime,
    bayes_average = excluded.bayes_average,
    ingested_at   = CURRENT_TIMESTAMP;

-- SCHRITT 5: Ergebnis prüfen
-- Erwartet: neuer Name, bayes_average 7.1, neuerer ingested_at,
--           Zuordnung in game_mechanics weiterhin vorhanden (1 Zeile)
SELECT game_id, name, bayes_average, ingested_at FROM games;
SELECT * FROM game_mechanics;

-- NEGATIVTESTS (Schritt 6 bis 8) – jeder MUSS mit Fehler abbrechen.
-- Einzeln ausführen, da die Ausführung beim ersten Fehler stoppt.

-- SCHRITT 6: Zuordnung zu nicht existierender Mechanik
-- Erwartet: FOREIGN KEY constraint failed
INSERT INTO game_mechanics (game_id, mechanic_id) VALUES (13, 9999);

-- SCHRITT 7: Mechanik ohne BGG-ID
-- Erwartet: NOT NULL constraint failed: mechanics.mechanic_id
INSERT INTO mechanics (mechanic_name) VALUES ('Worker Placement');

-- SCHRITT 8: Spiel ohne BGG-ID
-- Erwartet: NOT NULL constraint failed: games.game_id
INSERT INTO games (name) VALUES ('Spiel ohne ID');

-- SCHRITT 9: Aufräumen
-- Löscht Catan, die Zuordnung verschwindet per ON DELETE CASCADE.
DELETE FROM games WHERE game_id = 13;
DELETE FROM mechanics WHERE mechanic_id = 2072;

-- SCHRITT 10: Kontrolle – alle drei Werte müssen 0 sein
SELECT
    (SELECT COUNT(*) FROM games)          AS games,
    (SELECT COUNT(*) FROM mechanics)      AS mechanics,
    (SELECT COUNT(*) FROM game_mechanics) AS game_mechanics;
