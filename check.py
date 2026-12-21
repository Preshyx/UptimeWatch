
import requests
import time
import argparse
import json


def check_website(url):
    start_time = time.perf_counter()

    try:
        response = requests.get(url, timeout=5)
        response_time = (time.perf_counter() - start_time) * 1000

        if response.status_code >= 400:
            status = "DOWN"
        else:
            status = "UP"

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
        with open("sites.txt", "r") as file:
            websites = [
                line.strip()
                for line in file
                if line.strip()
            ]

    except FileNotFoundError:
        print("Error: sites.txt was not found.")
        return 1

    results = []

    for url in websites:
        results.append(check_website(url))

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

    return 1 if any_down else 0


if __name__ == "__main__":
    raise SystemExit(main())
