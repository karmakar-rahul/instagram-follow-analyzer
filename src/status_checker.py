"""
status_checker.py
------------------
Checks whether Instagram usernames still resolve to a live, active account.

IMPORTANT - read before using:
  - Instagram does not provide a public API for this. The only way is to
    request the public profile page and inspect the response.
  - Without being logged in, Instagram very often serves the SAME generic
    page shell for both real and nonexistent usernames (a "log in to see
    this" wall), especially once it suspects automated traffic. A 200
    status code by itself proves nothing - so this module only returns
    "active" when it finds a concrete signal (the username actually
    appearing in the page's <title>/og:title), and falls back to
    "unknown" whenever it can't be sure. This trades some unresolved
    results for far fewer false positives.
  - Instagram rate-limits / temporarily blocks automated requests. This
    module deliberately goes SLOW (a delay between requests, with simple
    backoff if it detects it's being throttled).
  - This queries Instagram's servers directly. Doing this at high volume /
    high frequency is against Instagram's Terms of Service. Use modest
    batch sizes and delays (the defaults are intentionally conservative).
"""

import json
import os
import re
import time
import unicodedata

import requests

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}

DEAD_MARKERS = (
    "sorry, this page isn't available",
    "page not found",
    "the link you followed may be broken",
)

# Instagram shows this kind of title when it serves the generic logged-out
# wall instead of real profile info - this is NOT evidence either way.
GENERIC_WALL_MARKERS = (
    "login • instagram",
    "instagram - log in",
    "create an account",
)

TITLE_RE = re.compile(r"<title>(.*?)</title>", re.IGNORECASE | re.DOTALL)
OG_TITLE_RE = re.compile(r'property="og:title"\s+content="(.*?)"', re.IGNORECASE)

STATUS_ACTIVE = "active"
STATUS_DEAD = "dead"
STATUS_UNKNOWN = "unknown"
STATUS_UNCHECKED = "unchecked"

# Instagram export placeholder for accounts you followed that have since
# been deleted - shows up literally as "__deleted_user_<hash>" or similar.
# No need to ever hit the network for these - they're guaranteed dead.
DELETED_PLACEHOLDER_PREFIXES = ("__deleted", "instagramuser")


def _normalize(username):
    return unicodedata.normalize("NFC", username).strip().lower()


def _default_cache_path():
    return os.path.join("data", "status_cache.json")


def load_cache(cache_path=None):
    cache_path = cache_path or _default_cache_path()
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}


def save_cache(cache, cache_path=None):
    cache_path = cache_path or _default_cache_path()
    os.makedirs(os.path.dirname(cache_path) or ".", exist_ok=True)
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2)


def check_username(username, session=None, timeout=6):
    """
    Returns one of: STATUS_ACTIVE, STATUS_DEAD, STATUS_UNKNOWN
    Only returns ACTIVE when the username is concretely confirmed in the
    page content - otherwise returns UNKNOWN rather than guessing.
    """
    norm = _normalize(username)
    if norm.startswith(DELETED_PLACEHOLDER_PREFIXES):
        return STATUS_DEAD

    url = f"https://www.instagram.com/{username}/"
    requester = session or requests

    try:
        resp = requester.get(url, headers=HEADERS, timeout=timeout, allow_redirects=True)
    except requests.RequestException:
        return STATUS_UNKNOWN

    if resp.status_code == 404:
        return STATUS_DEAD
    if resp.status_code == 429:
        return STATUS_UNKNOWN
    if resp.status_code != 200:
        return STATUS_UNKNOWN

    text = resp.text
    lower = text.lower()

    if any(marker in lower for marker in DEAD_MARKERS):
        return STATUS_DEAD

    title_match = TITLE_RE.search(text)
    title = title_match.group(1).strip().lower() if title_match else ""

    if any(marker in title for marker in GENERIC_WALL_MARKERS):
        # Instagram served the generic logged-out wall instead of real
        # profile info - we genuinely can't tell from this.
        return STATUS_UNKNOWN

    if f"@{norm}" in title:
        return STATUS_ACTIVE

    og_match = OG_TITLE_RE.search(text)
    if og_match and norm in og_match.group(1).lower():
        return STATUS_ACTIVE

    return STATUS_UNKNOWN


def check_usernames_bulk(
    usernames,
    delay=2.0,
    max_checks=50,
    cache=None,
    cache_path=None,
    progress_callback=None,
):
    """
    Checks a list of usernames.

    cache : optional dict {username: status} to use INSTEAD of the on-disk
            cache. If provided, it is updated in place and nothing is
            written to disk - use this for per-session caching (e.g. in
            the Streamlit app) so data isn't persisted between users/runs.
            If omitted, falls back to a JSON file on disk (data/status_cache.json)
            - convenient for repeated CLI runs on your own machine.

    delay        : base seconds to wait between live requests.
    max_checks   : hard cap on how many NEW (uncached) usernames are
                   checked in this call.
    progress_callback : optional fn(done, total, username, status).

    Returns a dict {username: status} covering every username passed in.
    """
    using_disk_cache = cache is None
    working_cache = load_cache(cache_path) if using_disk_cache else cache

    results = {}
    to_check = [u for u in usernames if u not in working_cache]
    if max_checks is not None:
        to_check = to_check[:max_checks]

    total = len(to_check)
    session = requests.Session()

    consecutive_unknown = 0
    current_delay = delay

    for i, username in enumerate(to_check, start=1):
        status = check_username(username, session=session)
        working_cache[username] = status
        results[username] = status

        if progress_callback:
            progress_callback(i, total, username, status)

        # Simple backoff: several "unknown" in a row usually means we're
        # being throttled - slow down rather than burn through the batch
        # producing useless results.
        if status == STATUS_UNKNOWN:
            consecutive_unknown += 1
        else:
            consecutive_unknown = 0
            current_delay = delay

        if consecutive_unknown >= 5:
            current_delay = min(current_delay * 2, 30.0)
            consecutive_unknown = 0

        if i < total:
            time.sleep(current_delay)

    if using_disk_cache:
        save_cache(working_cache, cache_path)

    for u in usernames:
        if u not in results:
            results[u] = working_cache.get(u, STATUS_UNCHECKED)

    return results