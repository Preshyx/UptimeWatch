import argparse
import json
import os
import time
from datetime import UTC, datetime
from pathlib import Path

import requests

TIMEOUT = float(os.getenv("TIMEOUT", "5"))
SITES_FILE = Path(os.getenv("SITES_FILE", "sites.txt"))
RESULTS_FILE = Path(os.getenv("RESULTS_FILE", "results/history.json"))
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")


def check_site(url):
    start_time = time.perf_counter()

    try:
        response = requests.get(url, timeout=TIMEOUT)
        response_time = (time.perf_counter() - start_time) * 1000

        status = "DOWN" if response.status_code >= 400 else "UP"

        return {
            "website": url,
            "status": status,
            "status_code": response.status_code,
            "response_time_ms": round(response_time, 2),
            "error": None,
        }

    except requests.exceptions.RequestException as error:
        response_time = (time.perf_counter() - start_time) * 1000

        return {
            "website": url,
            "status": "DOWN",
            "status_code": "ERROR",
            "response_time_ms": round(response_time, 2),
            "error": str(error),
        }


def load_sites(sites_file=None):
    file_path = Path(sites_file) if sites_file else SITES_FILE

    with open(file_path, "r", encoding="utf-8") as file:
        return [
            line.strip()
            for line in file
            if line.strip()
        ]


def save_history(results, results_file=None):
    file_path = Path(results_file) if results_file else RESULTS_FILE

    file_path.parent.mkdir(parents=True, exist_ok=True)

    history = []

    if file_path.exists():
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                history = json.load(file)

            if not isinstance(history, list):
                history = []

        except (json.JSONDecodeError, OSError):
            print(
                "Warning: History file is missing or corrupted. "
                "Starting fresh."
            )

    timestamp = datetime.now(UTC).isoformat()

    for result in results:
        history.append({
            "time": timestamp,
            **result,
        })

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4)


def get_previous_status(results_file, website):
    file_path = Path(results_file) if results_file else RESULTS_FILE

    if not file_path.exists():
        return None

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            history = json.load(file)

        if not isinstance(history, list):
            return None

    except (json.JSONDecodeError, OSError):
        return None

    previous = None

    for record in reversed(history):
        if record.get("website") == website:
            previous = record.get("status")
            break

    return previous


def send_discord_alert(down_results, webhook_url):
    if not webhook_url:
        return

    if not down_results:
        return

    lines = []

    for result in down_results:
        error_text = result["error"] or f"HTTP {result['status_code']}"
        lines.append(
            f"• {result['website']} — {result['status']} "
            f"({error_text})"
        )

    description = "\n".join(lines)

    payload = {
        "embeds": [{
            "title": "UptimeWatch Downtime Alert",
            "description": description,
            "color": 15158332,
            "timestamp": datetime.now(UTC).isoformat(),
            "footer": {
                "text": "UptimeWatch",
            },
        }],
    }

    try:
        requests.post(
            webhook_url,
            json=payload,
            timeout=10,
        )
    except requests.exceptions.RequestException:
        pass


def send_discord_recovery_alert(up_results, webhook_url):
    if not webhook_url:
        return

    if not up_results:
        return

    lines = []

    for result in up_results:
        lines.append(
            f"• {result['website']} — {result['status']} "
            f"(HTTP {result['status_code']})"
        )

    description = "\n".join(lines)

    payload = {
        "embeds": [{
            "title": "UptimeWatch Recovery Alert",
            "description": description,
            "color": 3066993,
            "timestamp": datetime.now(UTC).isoformat(),
            "footer": {
                "text": "UptimeWatch",
            },
        }],
    }

    try:
        requests.post(
            webhook_url,
            json=payload,
            timeout=10,
        )
    except requests.exceptions.RequestException:
        pass


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check the uptime of multiple websites."
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Display results in JSON format.",
    )

    args = parser.parse_args(argv)

    try:
        websites = load_sites()

    except OSError as error:
        print(f"Error: Could not read {SITES_FILE}: {error}")
        return 2

    results = [check_site(url) for url in websites]

    any_down = any(
        result["status"] == "DOWN"
        for result in results
    )

    newly_down = [
        result
        for result in results
        if result["status"] == "DOWN"
        and get_previous_status(RESULTS_FILE, result["website"]) != "DOWN"
    ]

    newly_up = [
        result
        for result in results
        if result["status"] == "UP"
        and get_previous_status(RESULTS_FILE, result["website"]) == "DOWN"
    ]

    if newly_down:
        send_discord_alert(newly_down, DISCORD_WEBHOOK_URL)

    if newly_up:
        send_discord_recovery_alert(newly_up, DISCORD_WEBHOOK_URL)

    try:
        save_history(results)

    except OSError as error:
        print(f"Error: Could not save monitoring history: {error}")
        return 2

    if args.json:
        print(json.dumps(results, indent=4))

    else:
        print("\nWEBSITE UPTIME CHECKER")
        print("-" * 75)
        print(
            f"{'WEBSITE':<35} {'STATUS':<10} "
            f"{'CODE':<10} {'TIME (ms)':<12}"
        )
        print("-" * 75)

        for result in results:
            print(
                f"{result['website']:<35} "
                f"{result['status']:<10} "
                f"{result['status_code']!s:<10} "
                f"{result['response_time_ms']:.2f}"
            )

            if result["error"]:
                print(f"  Error: {result['error']}")

        print("-" * 75)

        if any_down:
            print("Some websites are DOWN.")
        else:
            print("All websites are UP.")

        print(f"History saved to: {RESULTS_FILE}")

    return 1 if any_down else 0


if __name__ == "__main__":
    raise SystemExit(main())