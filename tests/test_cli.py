"""Tests for CLI utilities."""

import pytest

from game_review_to_gif.cli import extract_game_id


def test_extract_game_id_from_numeric():
    assert extract_game_id("88286479479") == "88286479479"


def test_extract_game_id_from_analysis_url():
    url = "https://www.chess.com/analysis/game/live/88286479479?tab=review"
    assert extract_game_id(url) == "88286479479"


def test_extract_game_id_from_game_url():
    url = "https://www.chess.com/game/live/5177034436"
    assert extract_game_id(url) == "5177034436"


def test_extract_game_id_invalid():
    assert extract_game_id("not-a-valid-id") is None
    assert extract_game_id("") is None
