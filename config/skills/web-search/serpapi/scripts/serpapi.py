#!/usr/bin/env python3
"""Call the SerpApi REST API. The key stays out of the command line and out of the output.

Each uncached search uses one of the plan's monthly searches; `account` is free.

    serpapi.py account
    serpapi.py search engine=amazon k="usb c hub" amazon_domain=amazon.es
    serpapi.py search engine=amazon_product asin=B0XXXXXXXX amazon_domain=amazon.es
"""

import argparse
import http.client
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_URL = "https://serpapi.com"
CONFIG_HOME = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
KEY_FILE = CONFIG_HOME / "serpapi" / "api_key"
KEY_PAGE = "https://serpapi.com/manage-api-key"
TIMEOUT_SECONDS = 90
PRIVATE_ACCOUNT_FIELDS = ("api_key", "account_email", "account_id")


def request(path: str, params: dict[str, str]) -> str:
    """Return the response body, or exit with SerpApi's own message on any failure."""
    key = KEY_FILE.read_text(encoding="utf-8").strip() if KEY_FILE.is_file() else ""
    if not key:
        sys.exit(f"No SerpApi key. Save the key from {KEY_PAGE} in {KEY_FILE} (mode 600).")
    query = urllib.parse.urlencode({**params, "api_key": key})

    try:
        with urllib.request.urlopen(f"{API_URL}/{path}?{query}", timeout=TIMEOUT_SECONDS) as reply:
            status, body = reply.status, reply.read()
    except urllib.error.HTTPError as error:
        status, body = error.code, error.read()
    except (OSError, http.client.HTTPException) as error:
        sys.exit(f"SerpApi unreachable: {error}".replace(key, "<api_key>"))

    text = body.decode("utf-8", errors="replace").replace(key, "<api_key>")
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = None  # output=html and output=md answer with plain text

    # A search with no results answers HTTP 200 with a top-level "error".
    message = data.get("error") if isinstance(data, dict) else None
    if status != 200 or message:
        sys.exit(f"SerpApi error (HTTP {status}): {message or text[:300]}")
    return text


def cmd_account(_args: argparse.Namespace) -> None:
    """Print the plan and the searches left, without the fields that identify the user."""
    account = json.loads(request("account.json", {}))
    for field in PRIVATE_ACCOUNT_FIELDS:
        account.pop(field, None)
    print(json.dumps(account, indent=2))


def cmd_search(args: argparse.Namespace) -> None:
    """Run one search and print the raw response."""
    malformed = [param for param in args.params if "=" not in param or param.startswith("=")]
    if malformed:
        sys.exit(f"Parameters must be name=value, got: {' '.join(malformed)}")

    params = dict(param.split("=", 1) for param in args.params)
    # Without an engine SerpApi runs a Google search, which would spend a search by accident.
    if not params.get("engine"):
        sys.exit("Missing engine=<name>, for example engine=amazon")

    # A restrictor drops SerpApi's "error" field, and a failed search would then look empty.
    restrictor = params.get("json_restrictor")
    if restrictor and "error" not in restrictor.split(","):
        params["json_restrictor"] = f"{restrictor},error"
    print(request("search", params))


# ======================================================================================
#                                       ARGUMENTS
# ======================================================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_account = subparsers.add_parser("account", help="Plan and searches left; free")
    p_account.set_defaults(func=cmd_account)

    p_search = subparsers.add_parser("search", help="Run one search; uses one search unless cached")
    p_search.add_argument("params", nargs="+", metavar="name=value", help="SerpApi parameters")
    p_search.set_defaults(func=cmd_search)

    args = parser.parse_args()
    args.func(args)
