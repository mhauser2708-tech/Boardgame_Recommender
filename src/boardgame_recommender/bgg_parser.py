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

def get_int(item, path):
    """Return the value at path as int, or None if it is missing or 0."""
    value = get_value(item, path)
    if value is None:
        return None
    value_int = int(value)
    if value_int == 0:
        return None
    return value_int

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
    }