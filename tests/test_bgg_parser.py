import xml.etree.ElementTree as ET

from boardgame_recommender.bgg_parser import parse_game

COMPLETE_GAME_XML = """
<item type="boardgame" id="42">
    <name type="primary" value="Test Game" />
    <name type="alternate" value="Testspiel" />
    <minplayers value="2" />
    <maxplayers value="5" />
    <statistics>
        <ratings>
            <bayesaverage value="7.25" />
        </ratings>
    </statistics>
</item>
"""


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

