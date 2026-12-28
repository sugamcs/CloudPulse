import requests
from validator import validate_url
from urllib.parse import urljoin

url = "http://google.com"

max_redirects = 5
redirect_count = 0

while True:

    if not validate_url(url):
        print("Invalid or prohibited URL")
        break

    response = requests.get(
        url,
        timeout=5,
        allow_redirects=False
    )

    if response.is_redirect:

        if redirect_count >= max_redirects:
            print("Maximum redirects reached")
            break

        location = response.headers.get("Location")

        url = urljoin(url, location)

        redirect_count += 1

        print(f"Redirect {redirect_count}: {url}")

    else:
        print(f"Final URL: {url}")
        print(f"Status code: {response.status_code}")
        break