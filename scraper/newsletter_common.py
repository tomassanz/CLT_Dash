"""
Shared helpers for the newsletter scripts (send_newsletter.py, monitor_newsletter.py).
"""

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

SUBSCRIBERS_URL = "https://script.google.com/macros/s/AKfycbyaiac7v3g21NgLZ9cZK7xISffYOIhuJHW7xIA0Rrju2IjMBmh7dVThsabM2MNuyO7o1g/exec"
FROM_EMAIL = "CLT Fútbol <noticias@cltfutbol.com.uy>"
REPLY_TO = "tomas.sanz00@gmail.com"

# Resend free tier limits sends to 5/second. We throttle to 4/second to stay
# safely under it.
SEND_DELAY_SECONDS = 0.25
RATE_LIMIT_RETRY_DELAY_SECONDS = 2.0

# send_email() return values.
SEND_OK = "ok"          # delivered to Resend
SEND_FAILED = "failed"  # real problem with this address (bad email, etc.)
SEND_QUOTA = "quota"    # daily cap reached — no point trying more today

# Google Apps Script redirects to script.googleusercontent.com and can be slow
# on cold starts, so we use a generous timeout and retry with backoff.
FETCH_TIMEOUT_SECONDS = 45
FETCH_RETRIES = 4
FETCH_BACKOFF_SECONDS = (5, 15, 30)


def load_subscribers() -> list[dict]:
    api_key = os.environ.get("SUBSCRIBERS_API_KEY", "")
    if not api_key:
        sys.exit("ERROR: SUBSCRIBERS_API_KEY not set")
    url = f"{SUBSCRIBERS_URL}?key={urllib.parse.quote(api_key)}"

    raw = None
    for attempt in range(1, FETCH_RETRIES + 1):
        try:
            with urllib.request.urlopen(url, timeout=FETCH_TIMEOUT_SECONDS) as r:
                raw = json.loads(r.read())
            break
        except Exception as e:
            if attempt == FETCH_RETRIES:
                sys.exit(f"ERROR: could not fetch subscribers after {FETCH_RETRIES} attempts: {e}")
            wait = FETCH_BACKOFF_SECONDS[attempt - 1]
            print(f"  WARN: fetch attempt {attempt} failed ({e}), retrying in {wait}s...",
                  file=sys.stderr)
            time.sleep(wait)

    if isinstance(raw, dict) and raw.get("error"):
        sys.exit(f"ERROR: API rejected request ({raw['error']}) — verificá SUBSCRIBERS_API_KEY")

    # Deduplicate by email (keep first occurrence)
    seen = set()
    unique = []
    for sub in raw:
        email = sub.get("email", "").strip().lower()
        if email and email not in seen:
            seen.add(email)
            unique.append(sub)
    return unique


DATA_DIR = Path(__file__).parent.parent / "frontend" / "public" / "data"


def load_season_info() -> tuple[str | None, int | None]:
    """(estado, año) de la temporada según fixtures_live.json: estado es
    "por_arrancar", "en_curso" o "finalizada" (lo calcula json_generator.py).
    (None, None) si el archivo no está o no se puede leer."""
    try:
        data = json.loads((DATA_DIR / "fixtures_live.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None, None
    return data.get("status"), data.get("year")


def unsubscribe_url(email: str) -> str:
    return f"{SUBSCRIBERS_URL}?action=unsubscribe&email={urllib.parse.quote(email)}"


def send_email(api_key: str, to: str, subject: str, html: str, dry_run: bool) -> str:
    """Send one email. Returns SEND_OK, SEND_FAILED or SEND_QUOTA.

    SEND_QUOTA means the daily cap is spent: the caller should stop sending and
    queue whoever is left instead of burning through the rest of the list. We
    detect it without parsing Resend's error text: a 429 that survives one retry
    can't be the 5/second rate limit (that clears in 2s), so it's the daily cap.
    """
    if dry_run:
        print(f"[DRY RUN] To: {to} | Subject: {subject}")
        return SEND_OK

    import requests as req_lib
    unsubscribe = unsubscribe_url(to)
    payload = {
        "from": FROM_EMAIL,
        "reply_to": REPLY_TO,
        "to": [to],
        "subject": subject,
        "html": html,
        "headers": {
            "List-Unsubscribe": f"<{unsubscribe}>",
            "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
        },
    }
    headers = {"Authorization": f"Bearer {api_key}"}

    for attempt in (1, 2):
        try:
            r = req_lib.post("https://api.resend.com/emails", headers=headers,
                             json=payload, timeout=15)
            if r.ok:
                return SEND_OK
            # 402/403 are plan/quota blocks — retrying today won't help either.
            if r.status_code in (402, 403):
                print(f"  QUOTA reached on {to}: {r.status_code} {r.text}", file=sys.stderr)
                return SEND_QUOTA
            if r.status_code == 429:
                if attempt == 1:
                    time.sleep(RATE_LIMIT_RETRY_DELAY_SECONDS)
                    continue
                print(f"  QUOTA reached on {to}: {r.status_code} {r.text}", file=sys.stderr)
                return SEND_QUOTA
            print(f"  ERROR sending to {to}: {r.status_code} {r.text}", file=sys.stderr)
            return SEND_FAILED
        except Exception as e:
            if attempt == 1:
                time.sleep(RATE_LIMIT_RETRY_DELAY_SECONDS)
                continue
            print(f"  ERROR sending to {to}: {e}", file=sys.stderr)
            return SEND_FAILED
    return SEND_FAILED
