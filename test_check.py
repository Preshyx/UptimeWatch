
import json
import pytest
from unittest.mock import patch, Mock

from check import check_site, load_sites, save_history


def test_check_site_up():
    response = Mock()
    response.status_code = 200

    with patch("check.requests.get", return_value=response):
        result = check_site("https://example.com")

    assert result["status"] == "UP"
    assert result["status_code"] == 200
    assert result["error"] is None


def test_check_site_down():
    response = Mock()
    response.status_code = 503

    with patch("check.requests.get", return_value=response):
        result = check_site("https://example.com")

    assert result["status"] == "DOWN"
    assert result["status_code"] == 503


def test_load_sites_skips_blank_lines(tmp_path):
    sites_file = tmp_path / "sites.txt"

    sites_file.write_text(
        "https://google.com\n\n"
        "https://github.com\n   \n"
        "https://python.org\n"
    )

    result = load_sites(sites_file)

    assert result == [
        "https://google.com",
        "https://github.com",
        "https://python.org"
    ]


def test_save_history_appends_results(tmp_path):
    history_file = tmp_path / "history.json"

    history_file.write_text(
        json.dumps([{"website": "https://old.com"}])
    )

    results = [{
        "website": "https://new.com",
        "status": "DOWN",
        "status_code": 503,
        "response_time_ms": 100,
        "error": None
    }]

    save_history(results, history_file)

    with open(history_file, "r") as file:
        history = json.load(file)

    assert len(history) == 2
    assert history[1]["website"] == "https://new.com"
    assert history[1]["status"] == "DOWN"
    assert "time" in history[1]
