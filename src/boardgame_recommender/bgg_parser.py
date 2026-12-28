import xml.etree.ElementTree as ET

def get_value(item, path):
    """Return the 'value' attribute of the element at path, or None if it is missing."""
    element = item.find(path)
    if element is None:
        return None
    return element.get("value")
   

def get_float(item, path):
    """Return the value at path as float, or None if it is missing or 0."""
    value = get_value(item, path)
    if value is None:
        return None
    value_float = float(value)
    if value_float == 0:
        return None
    return value_float

def get_int(item, path, zero_is_none=True):
    """Return the value at path as int, or None if it is missing or 0 (unless zero_is_none is False)."""
    value = get_value(item, path)
    if value is None:
        return None
    value_int = int(value)
    if zero_is_none and value_int == 0:
        return None
    return value_int

def get_text(item, path):
    """Return the text of the element at path, or None if it is missing."""
    element = item.find(path)
    if element is None:
        return None
    return element.text

def parse_game(item) -> dict:
    """Extract the fields for the games table from a BGG <item> element."""
    primary_name = None
    for name in item.findall("name"):
        if name.get("type") == "primary":
            primary_name = name.get("value")
            break

    return {
        "game_id": int(item.get("id")),
        "name": primary_name,
        "game_type": item.get("type"),
        "min_players": get_int(item, "minplayers"),
        "max_players": get_int(item, "maxplayers"),
        "bayes_average": get_float(item, "statistics/ratings/bayesaverage"),
        "year_published": get_int(item, "yearpublished"),
        "playing_time": get_int(item, "playingtime"),
        "min_playtime": get_int(item, "minplaytime"),
        "max_playtime": get_int(item, "maxplaytime"),
        "min_age": get_int(item, "minage"),
        "average_weight": get_float(item, "statistics/ratings/averageweight"),
        "average_rating": get_float(item, "statistics/ratings/average"),
        "users_rated": get_int(item, "statistics/ratings/usersrated", zero_is_none=False),
        "image_url": get_text(item, "image"),
    }

def parse_links(item, link_type: str) -> list[dict]:
    """Return id and name of all <link> elements of the given type."""
    results = []
    for link in item.findall("link"):
        if link.get("type") == link_type:
            results.append({
                "id": int(link.get("id")),
                "name": link.get("value"),
            })
    return results

def get_item(xml_text: str):
    """Return the <item> element from a BGG response, or None if there is none."""
    root = ET.fromstring(xml_text)
    return root.find("item")


