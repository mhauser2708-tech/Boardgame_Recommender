import time

import requests

BGG_THING_URL = "https://boardgamegeek.com/xmlapi2/thing"


def fetch_game_xml(game_id: int, token: str, retries: int = 3) -> str | None:
    """Fetch the BGG XML for one game."""
    for attempt in range(retries):
        # Anfrage an BGG schicken (URL, params mit id und stats, Header mit Token)
        response = requests.get(
            BGG_THING_URL,
            params={"id": game_id, "stats": 1},
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )
        # 200: den XML-Text zurückgeben
        if response.status_code == 200:
            return response.text
        # 404: None zurückgeben
        if response.status_code == 404:
            return None
        # 429: warten und neu versuchen (nach dem letzten Versuch nicht mehr warten)
        if response.status_code == 429:
            if attempt < retries - 1:
                time.sleep(5)
                continue
        # alles andere: raise_for_status()
        response.raise_for_status()
    # alle Versuche aufgebraucht
    return None