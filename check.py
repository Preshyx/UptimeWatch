
import requests
import time
import argparse
import json
import os
from pathlib import Path
from datetime import datetime, timezone


TIMEOUT = float(os.getenv("TIMEOUT", "5"))
SITES_FILE = Path(os.getenv("SITES_FILE", "sites.txt"))
RESULTS_FILE = Path(os.getenv("RESULTS_FILE", "results/history.json"))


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
            "error": None
        }

    except requests.exceptions.RequestException as error:
        response_time = (time.perf_counter() - start_time) * 1000

        return {
            "website": url,
            "status": "DOWN",
            "status_code": "ERROR",
            "response_time_ms": round(response_time, 2),
            "error": str(error)
        }


def load_sites(sites_file=None):
    file_path = Path(sites_file) if sites_file else SITES_FILE

    with open(file_path, "r") as file:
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
            with open(file_path, "r") as file:
                history = json.load(file)

            if not isinstance(history, list):
                history = []

        except (json.JSONDecodeError, OSError):
            print("Warning: History file is missing or corrupted. Starting fresh.")

    timestamp = datetime.now(timezone.utc).isoformat()

    for result in results:
        entry = {
            "time": timestamp,
            **result
        }
        history.append(entry)

    with open(file_path, "w") as file:
        json.dump(history, file, indent=4)


def main():
    parser = argparse.ArgumentParser(
        description="Check the uptime of multiple websites."
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Display results in JSON format."
    )

    args = parser.parse_args()

    try:
        websites = load_sites()

    except FileNotFoundError:
        print(f"Error: {SITES_FILE} was not found.")
        return 1

    results = []

    for url in websites:
        results.append(check_site(url))

    save_history(results)

    any_down = any(
        result["status"] == "DOWN"
        for result in results
    )

    if args.json:
        print(json.dumps(results, indent=4))

    else:
        print("\nWEBSITE UPTIME CHECKER")
        print("-" * 75)
        print(f"{'WEBSITE':<35} {'STATUS':<10} {'CODE':<10} {'TIME (ms)':<12}")
        print("-" * 75)

        for result in results:
            print(
                f"{result['website']:<35} "
                f"{result['status']:<10} "
                f"{str(result['status_code']):<10} "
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
