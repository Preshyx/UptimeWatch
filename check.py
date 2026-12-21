
import requests
import time

def check_website(url):
    try:
        start_time = time.time()

        response = requests.get(url, timeout=5)

        response_time = (time.time() - start_time) * 1000

        if response.status_code < 400:
            status = "UP"
        else:
            status = "DOWN"

        return status, response.status_code, response_time

    except requests.exceptions.RequestException:
        return "DOWN", "ERROR", 0


def main():
    with open("sites.txt", "r") as file:
        websites = file.readlines()

    any_down = False

    print("\nWEBSITE UPTIME CHECKER")
    print("-" * 65)
    print(f"{'WEBSITE':<35} {'STATUS':<10} {'CODE':<10} {'TIME (ms)'}")
    print("-" * 65)

    for website in websites:
        url = website.strip()

        if not url:
            continue

        status, code, response_time = check_website(url)

        print(f"{url:<35} {status:<10} {code!s:<10} {response_time:.2f}")

        if status == "DOWN":
            any_down = True

    print("-" * 65)

    if any_down:
        print("Some websites are DOWN.")
        return 1

    print("All websites are UP.")
    return 0


if __name__ == "__main__":
    exit(main())
