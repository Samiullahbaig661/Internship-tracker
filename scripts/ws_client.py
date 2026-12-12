"""Raw WebSocket client for the InternTrack notification socket.

Logs in over HTTP, then listens on /ws/notifications/ and prints every message.

Usage (PowerShell):
    $env:WS_EMAIL = "student@example.edu"; $env:WS_PASSWORD = "..."
    python scripts/ws_client.py --base http://localhost:8000
"""

import argparse
import asyncio
import getpass
import json
import os
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar

from websockets.asyncio.client import connect
from websockets.exceptions import InvalidStatus


def login(base_url, email, password):
    jar = CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    opener.open(f"{base_url}/login/").read()
    token = next((c.value for c in jar if c.name == "csrftoken"), "")
    body = urllib.parse.urlencode(
        {"email": email, "password": password, "csrfmiddlewaretoken": token}
    ).encode()
    request = urllib.request.Request(
        f"{base_url}/login/",
        data=body,
        headers={"X-CSRFToken": token, "Referer": f"{base_url}/login/"},
    )
    opener.open(request).read()
    if not any(c.name == "sessionid" for c in jar):
        raise SystemExit("Login failed: check the email and password.")
    return "; ".join(f"{c.name}={c.value}" for c in jar)


async def listen(ws_url, origin, cookie):
    async with connect(
        ws_url, origin=origin, additional_headers={"Cookie": cookie}
    ) as socket:
        print(f"Connected to {ws_url}. Waiting for notifications (Ctrl+C to stop).")
        async for raw in socket:
            print(json.dumps(json.loads(raw), indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://localhost:8000")
    parser.add_argument("--email", default=os.environ.get("WS_EMAIL"))
    parser.add_argument("--password", default=os.environ.get("WS_PASSWORD"))
    args = parser.parse_args()
    base = args.base.rstrip("/")
    email = args.email or input("Email: ")
    password = args.password or getpass.getpass("Password: ")
    cookie = login(base, email, password)
    ws_url = base.replace("http", "ws", 1) + "/ws/notifications/"
    try:
        asyncio.run(listen(ws_url, base, cookie))
    except InvalidStatus as exc:
        raise SystemExit(f"Server refused the WebSocket: {exc}") from exc
    except KeyboardInterrupt:
        print("\nDisconnected.")


if __name__ == "__main__":
    main()
