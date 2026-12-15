#!/usr/bin/env python3
"""Run a command through the US residential proxy (SERPINTEL_PROXY_* settings), never printing credentials.

Usage: python study/us_proxy.py [--check] -- <command ...>
Sets HTTP(S)_PROXY for the child (httpx honours them), keeps the Wayback Machine direct,
and refuses to run unless the exit is in the US.
"""
import json, os, re, secrets, subprocess, sys
from pathlib import Path
import httpx

ENV = Path(os.environ.get("NYC_PROXY_ENV", ".env"))  # file holding SERPINTEL_PROXY_* settings


def proxy_url(session: str) -> str:
    env = {}
    for line in ENV.read_text().splitlines():
        m = re.match(r'^\s*(SERPINTEL_PROXY_[A-Z_]+)\s*=\s*"?([^"]*)"?\s*$', line)
        if m:
            env[m.group(1)] = m.group(2)
    return env["SERPINTEL_PROXY_TEMPLATE"].format(
        host=env["SERPINTEL_PROXY_HOST"], port=env["SERPINTEL_PROXY_PORT"],
        user=env.get("SERPINTEL_PROXY_USER", ""), password=env.get("SERPINTEL_PROXY_PASSWORD", env.get("SERPINTEL_PROXY_PASS", "")),
        country="us", session=session)


def main():
    args = sys.argv[1:]
    cmd = args[args.index("--") + 1:] if "--" in args else []
    url = proxy_url(secrets.token_hex(6))
    d = httpx.get("https://ipinfo.io/json", proxy=url, timeout=30).json()
    exit_info = {k: d.get(k) for k in ("country", "region", "city", "org")}
    print("exit:", json.dumps(exit_info), file=sys.stderr)
    if exit_info["country"] != "US":
        sys.exit("exit is not US; stopping")
    if not cmd:
        return
    env = dict(os.environ, HTTP_PROXY=url, HTTPS_PROXY=url, http_proxy=url, https_proxy=url,
               NO_PROXY="web.archive.org,archive.org,ipinfo.io", no_proxy="web.archive.org,archive.org,ipinfo.io")
    sys.exit(subprocess.call(cmd, env=env))


if __name__ == "__main__":
    main()
