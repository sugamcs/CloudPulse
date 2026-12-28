from urllib.parse import urlparse
import ipaddress
import socket


def validate_url(url):
    try:
        parsed = urlparse(url.strip())
        hostname = parsed.hostname
        scheme = parsed.scheme

        if scheme not in ("http", "https"):
            return False

        if not hostname:
            return False

        if parsed.username or parsed.password:
            return False

        expected_port = 443 if scheme == "https" else 80

        port = parsed.port

        if port is None:
            port = expected_port

        if port != expected_port:
            return False

        results = socket.getaddrinfo(hostname, port)
        ips = []

        for result in results:
            ips.append(result[4][0])

        if not ips:
            return False

        for ip in ips:
            ip_object = ipaddress.ip_address(ip)

            if not ip_object.is_global or ip_object.is_multicast:
                return False

        return True

    except (socket.gaierror, ValueError):
        return False