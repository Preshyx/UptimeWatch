import json
from datetime import UTC, datetime, timedelta
from unittest.mock import Mock, patch

import requests

from check import (
    check_site,
    get_previous_status,
    load_sites,
    main,
    save_history,
    send_discord_alert,
    send_discord_recovery_alert,
)
from generate_status_page import calculate_uptime_percentage


def test_check_site_up():
    response = Mock()
    response.status_code = 200

    with patch("check.requests.get", return_value=response):
        result = check_site("https://example.com")

    assert result["status"] == "UP"
    assert result["status_code"] == 200
    assert result["error"] is None


def test_check_site_down_invalid_url():
    with patch(
        "check.requests.get",
        side_effect=requests.exceptions.InvalidURL("Invalid URL"),
    ):
        result = check_site("not-a-valid-url")

    assert result["status"] == "DOWN"
    assert result["status_code"] == "ERROR"
    assert result["error"] is not None


def test_load_sites_skips_blank_lines(tmp_path):
    sites_file = tmp_path / "sites.txt"

    sites_file.write_text(
        "https://google.com\n\n"
        "https://github.com\n   \n"
        "https://python.org\n",
        encoding="utf-8",
    )

    result = load_sites(sites_file)

    assert result == [
        "https://google.com",
        "https://github.com",
        "https://python.org",
    ]


def test_save_history_appends_results(tmp_path):
    history_file = tmp_path / "history.json"

    history_file.write_text(
        json.dumps([{"website": "https://old.com"}]),
        encoding="utf-8",
    )

    results = [{
        "website": "https://new.com",
        "status": "DOWN",
        "status_code": "ERROR",
        "response_time_ms": 100,
        "error": "Connection error",
    }]

    save_history(results, history_file)

    with open(history_file, "r", encoding="utf-8") as file:
        history = json.load(file)

    assert len(history) == 2
    assert history[1]["website"] == "https://new.com"
    assert history[1]["status"] == "DOWN"
    assert "time" in history[1]


def test_get_previous_status_returns_none_when_file_missing(tmp_path):
    missing_file = tmp_path / "nonexistent.json"

    result = get_previous_status(missing_file, "https://example.com")

    assert result is None


def test_get_previous_status_returns_last_status(tmp_path):
    history_file = tmp_path / "history.json"

    history_file.write_text(
        json.dumps([
            {
                "website": "https://example.com",
                "status": "DOWN",
                "time": "2026-12-22T10:00:00+00:00",
            },
            {
                "website": "https://example.com",
                "status": "UP",
                "time": "2026-12-22T11:00:00+00:00",
            },
        ]),
        encoding="utf-8",
    )

    result = get_previous_status(history_file, "https://example.com")

    assert result == "UP"


def test_send_discord_alert_posts_webhook():
    down_results = [{
        "website": "https://example.com",
        "status": "DOWN",
        "status_code": "ERROR",
        "response_time_ms": 100,
        "error": "Connection error",
    }]

    with patch("check.requests.post") as mock_post:
        mock_post.return_value = Mock()
        send_discord_alert(down_results, "https://discord.com/api/webhooks/test")

    mock_post.assert_called_once()
    _args, kwargs = mock_post.call_args
    assert kwargs["json"]["embeds"][0]["title"] == "UptimeWatch Downtime Alert"
    assert kwargs["json"]["embeds"][0]["color"] == 15158332


def test_send_discord_recovery_alert_posts_webhook():
    up_results = [{
        "website": "https://example.com",
        "status": "UP",
        "status_code": 200,
        "response_time_ms": 50,
        "error": None,
    }]

    with patch("check.requests.post") as mock_post:
        mock_post.return_value = Mock()
        send_discord_recovery_alert(up_results, "https://discord.com/api/webhooks/test")

    mock_post.assert_called_once()
    _args, kwargs = mock_post.call_args
    assert kwargs["json"]["embeds"][0]["title"] == "UptimeWatch Recovery Alert"
    assert kwargs["json"]["embeds"][0]["color"] == 3066993


def test_send_discord_alert_skips_when_no_webhook():
    down_results = [{
        "website": "https://example.com",
        "status": "DOWN",
        "status_code": "ERROR",
        "response_time_ms": 100,
        "error": "Connection error",
    }]

    with patch("check.requests.post") as mock_post:
        send_discord_alert(down_results, None)

    mock_post.assert_not_called()


def test_send_discord_recovery_alert_skips_when_no_webhook():
    up_results = [{
        "website": "https://example.com",
        "status": "UP",
        "status_code": 200,
        "response_time_ms": 50,
        "error": None,
    }]

    with patch("check.requests.post") as mock_post:
        send_discord_recovery_alert(up_results, None)

    mock_post.assert_not_called()


def test_up_to_down_alert_fires_once(tmp_path):
    sites_file = tmp_path / "sites.txt"
    sites_file.write_text("https://example.com\n", encoding="utf-8")
    history_file = tmp_path / "history.json"
    history_file.write_text(
        json.dumps([{
            "website": "https://example.com",
            "status": "UP",
            "time": "2026-12-22T10:00:00+00:00",
        }]),
        encoding="utf-8",
    )

    down_response = Mock()
    down_response.status_code = 500

    with patch("check.SITES_FILE", sites_file), \
         patch("check.RESULTS_FILE", history_file), \
         patch("check.DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/test"), \
         patch("check.requests.get", return_value=down_response), \
         patch("check.send_discord_alert") as mock_alert:
        main([])

    mock_alert.assert_called_once()


def test_repeated_down_does_not_duplicate_alert(tmp_path):
    sites_file = tmp_path / "sites.txt"
    sites_file.write_text("https://example.com\n", encoding="utf-8")
    history_file = tmp_path / "history.json"
    history_file.write_text(
        json.dumps([{
            "website": "https://example.com",
            "status": "UP",
            "time": "2026-12-22T10:00:00+00:00",
        }]),
        encoding="utf-8",
    )

    down_response = Mock()
    down_response.status_code = 500

    call_count = 0

    def counting_alert(down_results, webhook_url):
        nonlocal call_count
        call_count += 1

    with patch("check.SITES_FILE", sites_file), \
         patch("check.RESULTS_FILE", history_file), \
         patch("check.DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/test"), \
         patch("check.requests.get", return_value=down_response), \
         patch("check.send_discord_alert", side_effect=counting_alert):
        main([])

    assert call_count == 1


def test_down_to_up_recovery_alert_fires_once(tmp_path):
    sites_file = tmp_path / "sites.txt"
    sites_file.write_text("https://example.com\n", encoding="utf-8")
    history_file = tmp_path / "history.json"
    history_file.write_text(
        json.dumps([{
            "website": "https://example.com",
            "status": "DOWN",
            "time": "2026-12-22T10:00:00+00:00",
        }]),
        encoding="utf-8",
    )

    up_response = Mock()
    up_response.status_code = 200

    with patch("check.SITES_FILE", sites_file), \
         patch("check.RESULTS_FILE", history_file), \
         patch("check.DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/test"), \
         patch("check.requests.get", return_value=up_response), \
         patch("check.send_discord_recovery_alert") as mock_alert:
        main([])

    mock_alert.assert_called_once()


def test_repeated_up_does_not_duplicate_recovery_alert(tmp_path):
    sites_file = tmp_path / "sites.txt"
    sites_file.write_text("https://example.com\n", encoding="utf-8")
    history_file = tmp_path / "history.json"
    history_file.write_text(
        json.dumps([{
            "website": "https://example.com",
            "status": "DOWN",
            "time": "2026-12-22T10:00:00+00:00",
        }]),
        encoding="utf-8",
    )

    up_response = Mock()
    up_response.status_code = 200

    call_count = 0

    def counting_alert(up_results, webhook_url):
        nonlocal call_count
        call_count += 1

    with patch("check.SITES_FILE", sites_file), \
         patch("check.RESULTS_FILE", history_file), \
         patch("check.DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/test"), \
         patch("check.requests.get", return_value=up_response), \
         patch("check.send_discord_recovery_alert", side_effect=counting_alert):
        main([])

    assert call_count == 1


def test_calculate_uptime_percentage_all_up():
    now = datetime.now(UTC)
    recent = (now - timedelta(hours=1)).isoformat()
    history = [
        {"website": "https://a.com", "status": "UP", "time": recent},
        {"website": "https://a.com", "status": "UP", "time": recent},
    ]

    assert calculate_uptime_percentage(history, "https://a.com") == 100.0


def test_calculate_uptime_percentage_mixed():
    now = datetime.now(UTC)
    recent = (now - timedelta(hours=1)).isoformat()
    history = [
        {"website": "https://a.com", "status": "UP", "time": recent},
        {"website": "https://a.com", "status": "DOWN", "time": recent},
    ]

    assert calculate_uptime_percentage(history, "https://a.com") == 50.0


def test_excludes_records_older_than_24h():
    now = datetime.now(UTC)
    recent = (now - timedelta(hours=1)).isoformat()
    old = (now - timedelta(hours=25)).isoformat()
    history = [
        {"website": "https://a.com", "status": "UP", "time": recent},
        {"website": "https://a.com", "status": "DOWN", "time": old},
    ]

    assert calculate_uptime_percentage(history, "https://a.com") == 100.0


def test_no_records_in_window_returns_none():
    now = datetime.now(UTC)
    old = (now - timedelta(hours=25)).isoformat()
    history = [
        {"website": "https://a.com", "status": "DOWN", "time": old},
    ]

    assert calculate_uptime_percentage(history, "https://a.com") is None


def test_unknown_website_returns_none():
    history = []

    assert calculate_uptime_percentage(history, "https://nonexistent.com") is None