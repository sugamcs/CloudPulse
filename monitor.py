import requests
import time


def request_checker(url):
    start_time = time.perf_counter()

    try:
        request_one = requests.get(url, timeout=5.0)
        code = request_one.status_code
        elapsed = (time.perf_counter() - start_time) * 1000

        if code in range(200, 300):
            message = "Successful request"
        elif code in range(300, 400):
            message = "Redirection"
        elif code in range(400, 500):
            message = "Client error"
        elif code in range(500, 600):
            message = "Server error"
        else:
            message = "Unknown status code"

        return {
            "url": url,
            "status_code": code,
            "reachable": True,
            "latency_ms": round(elapsed, 2),
            "message": message
        }

    except requests.exceptions.Timeout:
        elapsed = (time.perf_counter() - start_time) * 1000

        return {
            "url": url,
            "status_code": None,
            "reachable": None,
            "latency_ms": round(elapsed, 2),
            "message": "Timeout"
        }

    except requests.exceptions.ConnectionError:
        elapsed = (time.perf_counter() - start_time) * 1000

        return {
            "url": url,
            "status_code": None,
            "reachable": False,
            "latency_ms": round(elapsed, 2),
            "message": "Connection failed"
        }


def main():
    url_input = input("Enter the URL: ").strip()

    if not url_input:
        print("Please enter a valid URL")
        return

    if not url_input.startswith(("https://", "http://")):
        url_input = "https://" + url_input

    result = request_checker(url_input)

    print("Website:", result["url"])
    print("Status code:", result["status_code"])
    print("Reachable:", result["reachable"])
    print("Response time:", result["latency_ms"], "ms")
    print("Message:", result["message"])


if __name__ == "__main__":
    main()