import sqlite3
import pandas as pd

from boardgame_recommender.bgg_client import fetch_game_xml
from boardgame_recommender.bgg_parser import get_item, parse_game, parse_links
from boardgame_recommender.db import save_categories, save_game, save_mechanics


def ingest_game(conn: sqlite3.Connection, game_id: int, token: str) -> bool:
    """Fetch one game from BGG and save it. Return False if the game does not exist."""
    xml_text = fetch_game_xml(game_id, token)
  
    if xml_text is None:
        return False
    
    item = get_item(xml_text)
    if item is None:
        return False
    
    game = parse_game(item)
    mechanics = parse_links(item, "boardgamemechanic")
    categories = parse_links(item, "boardgamecategory")

    save_game(conn, game)
    save_mechanics(conn, game_id, mechanics)
    save_categories(conn, game_id, categories)

    conn.commit()
    return True




def load_top_game_ids(csv_path: str, n: int) -> list[int]:
    """Return the IDs of the n highest-ranked base games from the BGG ranks CSV."""
    df = pd.read_csv(csv_path)
    df = df[df["is_expansion"] != 1]
    df = df[df["rank"]>0]
    df = df.sort_values("rank", ascending = True)
    df = df.head(n)
    return df["id"].tolist()
  