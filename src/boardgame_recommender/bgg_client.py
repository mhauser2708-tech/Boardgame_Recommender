import time

import requests

BGG_THING_URL = "https://boardgamegeek.com/xmlapi2/thing"


def fetch_game_xml(game_id: int, token: str, retries: int = 3) -> str | None:
    """Fetch the BGG XML for one game."""
    for attempt in range(retries):
        response = requests.get(
            BGG_THING_URL,
            params={"id": game_id, "stats": 1},
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )

        if response.status_code == 200:
            return response.text
        
        if response.status_code == 404:
            return None

        if response.status_code in (429, 500, 503):
            if attempt < retries - 1:
                time.sleep(30)
                continue

        response.raise_for_status()
  
    return None