import requests
import time

from urllib.parse import urljoin
from validator import validate_url


MAX_REDIRECTS = 5

REDIRECT_CODES = (301, 302, 303, 307, 308)


def request_checker(url):

    original_url = url
    current_url = url
    redirect_count = 0

    start = time.perf_counter()

    def build_result(status_code, reachable, message):

        latency = round(
            (time.perf_counter() - start) * 1000, 2
        )

        return {
            "url": original_url,
            "final_url": current_url,
            "status_code": status_code,
            "reachable": reachable,
            "latency_ms": latency,
            "redirect_count": redirect_count,
            "message": message
        }

    try:
        with requests.Session() as session:

            session.trust_env = False

            while True:

                if not validate_url(current_url):

                    if redirect_count == 0:
                        return build_result(
                            None,
                            None,
                            "Invalid or prohibited URL"
                        )

                    return build_result(
                        None,
                        None,
                        "Redirect destination prohibited"
                    )

                with session.get(
                    current_url,
                    timeout=5,
                    allow_redirects=False,
                    stream=True
                ) as response:

                    status_code = response.status_code

                    if status_code in REDIRECT_CODES:

                        location = response.headers.get("Location")

                        if not location:
                            return build_result(
                                status_code,
                                True,
                                "Missing redirect location"
                            )

                        if redirect_count >= MAX_REDIRECTS:
                            return build_result(
                                status_code,
                                True,
                                "Too many redirects"
                            )

                        current_url = urljoin(
                            current_url, location
                        )

                        redirect_count += 1

                        continue

                    if 200 <= status_code < 300:
                        message = "Website is healthy"

                    elif 300 <= status_code < 400:
                        message = "Redirection"

                    elif 400 <= status_code < 500:
                        message = "Client error"

                    elif 500 <= status_code < 600:
                        message = "Server error"

                    else:
                        message = "Unknown status"

                    return build_result(
                        status_code,
                        True,
                        message
                    )

    except requests.exceptions.Timeout:
        return build_result(
            None,
            None,
            "Request timed out"
        )

    except requests.exceptions.ConnectionError:
        return build_result(
            None,
            False,
            "Connection failed"
        )

    except (requests.exceptions.RequestException, ValueError):
        return build_result(
            None,
            None,
            "Request failed"
        )


def main():
    url = input("Enter URL: ").strip()

    if not url:
        print("Please enter a URL")
        return

    if "://" not in url:
        url = "https://" + url

    print(request_checker(url))


if __name__ == "__main__":
    main()