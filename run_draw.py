#!/usr/bin/env python3
"""urnetwork-proxy-tools — a small CLI for the URnetwork (BringYour) API.

Draw, list, test, and remove proxy clients on a URnetwork account, and
export ready-to-use client configs.

Configuration (no secrets in code):
    URNETWORK_API_KEY       your long-lived URnetwork API key
    URNETWORK_API_KEY_FILE  optional path to a file containing the key
                            (used only if URNETWORK_API_KEY is unset)

Usage:
    python run_draw.py locations                 # list provider locations
    python run_draw.py find <location_id>        # find providers in a location
    python run_draw.py draw <location_id>        # draw (create) a proxy client
    python run_draw.py remove <client_id>        # remove a proxy client
"""

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

API = "https://api.bringyour.com"


def load_key():
    """Load the API key from the environment. Never hardcode keys."""
    key = os.environ.get("URNETWORK_API_KEY")
    if key:
        return key.strip()
    key_file = os.environ.get("URNETWORK_API_KEY_FILE")
    if key_file and os.path.exists(key_file):
        with open(key_file) as f:
            return f.read().strip()
    return None


def req(method, path, body=None, key=None, timeout=30):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(API + path, data=data, method=method)
    r.add_header("Content-Type", "application/json")
    if key:
        r.add_header("Authorization", f"Bearer {key}")
    with urllib.request.urlopen(r, timeout=timeout) as resp:
        return json.loads(resp.read().decode() or "{}")


def test_proxy(hostport, token, tries=3):
    """Check the exit IP of a drawn proxy a few times via curl."""
    hostport = hostport.replace("http://", "").replace("https://", "")
    ips = []
    for _ in range(tries):
        try:
            out = subprocess.run(
                ["curl", "-s", "-m", "20", "--proxy", f"http://{hostport}",
                 "--proxy-user", f"{token}:", "https://api.ipify.org"],
                capture_output=True, text=True, timeout=25,
            )
            ips.append(out.stdout.strip())
        except Exception:
            ips.append("")
        time.sleep(2)
    return ips


def ip_info(ip):
    try:
        with urllib.request.urlopen(
            f"http://ip-api.com/json/{ip}?fields=isp,org,as,hosting,proxy,country,city",
            timeout=15,
        ) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        return {"error": str(e)}


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "locations"
    key = load_key()
    if cmd == "locations":
        print(json.dumps(req("GET", "/network/provider-locations"), indent=2)[:8000])
    elif cmd == "draw":
        loc = argv[2]
        body = {"proxy_config": {"initial_device_state": {
            "location": {"connect_location_id": {"location_id": loc}}}}}
        print(json.dumps(req("POST", "/network/auth-client", body, key), indent=2))
    elif cmd == "remove":
        cid = argv[2]
        print(json.dumps(req("POST", "/network/remove-client", {"client_id": cid}, key), indent=2))
    elif cmd == "find":
        loc = argv[2]
        body = {"specs": [{"location_id": loc}], "count": 200}
        print(json.dumps(req("POST", "/network/find-providers2", body, key), indent=2)[:12000])
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
