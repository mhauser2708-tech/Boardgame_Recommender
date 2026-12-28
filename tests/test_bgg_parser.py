import xml.etree.ElementTree as ET

from boardgame_recommender.bgg_parser import parse_game, parse_links, get_item

COMPLETE_GAME_XML = """
<item type="boardgame" id="42">
    <name type="primary" value="Test Game" />
    <name type="alternate" value="Testspiel" />
    <link type="boardgamemechanic" id="2072" value="Dice Rolling" />
    <link type="boardgamemechanic" id="2073" value="Hand Management" />
    <link type="boardgamecategory" id="102" value="Strategy" />
    <link type="boardgamedesigner" id="103" value="Adventure" />
    <minplayers value="2" />
    <maxplayers value="5" />
    <statistics>
        <ratings>
            <bayesaverage value="7.25" />
        </ratings>
    </statistics>
</item>
"""
EMPTY_RESPONSE = '<?xml version="1.0" encoding="utf-8"?><items termsofuse="https://boardgamegeek.com/xmlapi/termsofuse"></items>'

RESPONSE_WITH_GAME = "<items>" + COMPLETE_GAME_XML + "</items>"

def test_parse_game_complete():
    item = ET.fromstring(COMPLETE_GAME_XML)
    result = parse_game(item)

    assert result["game_id"] == 42
    assert result["name"] == "Test Game"
    assert result["game_type"] == "boardgame"
    assert result["min_players"] == 2
    assert result["max_players"] == 5
    assert result["bayes_average"] == 7.25


def test_parse_game_missing_fields():
    sparse_item = ET.fromstring('<item type="boardgame" id="99999"><name type="primary" value="Obscure Game" /></item>')
    result = parse_game(sparse_item)
    assert result["min_players"] is None
    assert result["max_players"] is None
    assert result["bayes_average"] is None


def test_parse_game_zero_ratings_is_kept():
    zero_ratings_item = ET.fromstring("""
<item type="boardgame" id="12345">
    <name type="primary" value="Zero Ratings Game" />
    <statistics>
        <ratings>
            <bayesaverage value="0" />
            <usersrated value="0" />
        </ratings>
    </statistics>
</item>
""")
    result = parse_game(zero_ratings_item)
    assert result["users_rated"] == 0
    assert result["bayes_average"] is None


def test_parse_links_filters_by_type():
    item = ET.fromstring(COMPLETE_GAME_XML)

    mechanics = parse_links(item, "boardgamemechanic")
    categories = parse_links(item, "boardgamecategory")

    assert mechanics == [{"id": 2072, "name": "Dice Rolling"}, {"id": 2073, "name": "Hand Management"}]
    assert categories == [{"id": 102, "name": "Strategy"}]


def test_get_item_returns_game():
    # get_item mit RESPONSE_WITH_GAME aufrufen
    result = get_item(RESPONSE_WITH_GAME)
    # prüfen: Ergebnis ist nicht None und hat die id "42"
    assert result.get("id") == "42"

def test_get_item_returns_none_for_empty_response():
    
    result = get_item(EMPTY_RESPONSE)
    # prüfen: Ergebnis ist None
    assert result is None