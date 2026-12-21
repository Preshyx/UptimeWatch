
import requests
import time


def check_website(url):
    start_time = time.perf_counter()

    try:
        response = requests.get(url, timeout=5)

        response_time = (time.perf_counter() - start_time) * 1000

        if response.status_code >= 400:
            return "DOWN", response.status_code, response_time, None

        return "UP", response.status_code, response_time, None

    except requests.exceptions.RequestException as error:
        response_time = (time.perf_counter() - start_time) * 1000
        return "DOWN", "ERROR", response_time, str(error)


def main():
    with open("sites.txt", "r") as file:
        websites = file.readlines()

    any_down = False

    print("\nWEBSITE UPTIME CHECKER")
    print("-" * 75)
    print(f"{'WEBSITE':<35} {'STATUS':<10} {'CODE':<10} {'TIME (ms)':<12}")
    print("-" * 75)

    for website in websites:
        url = website.strip()

        if not url:
            continue

        status, code, response_time, error = check_website(url)

        print(
            f"{url:<35} {status:<10} "
            f"{str(code):<10} {response_time:.2f}"
        )

        if error:
            print(f"  Error: {error}")

        if status == "DOWN":
            any_down = True

    print("-" * 75)

    if any_down:
        print("Some websites are DOWN.")
        return 1

    print("All websites are UP.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
