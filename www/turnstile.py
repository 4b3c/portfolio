"""Cloudflare Turnstile: is this form token from a person? Each widget has its own
secret; the contact form's is CONTACT_TURNSTILE_SECRET (www/config.py), Just Math's
support form's is TURNSTILE_SECRET (justmath/)."""
import json
import urllib.parse
import urllib.request

from flask import current_app

VERIFY = "https://challenges.cloudflare.com/turnstile/v0/siteverify"


def human(secret, token, ip):
    """True if Turnstile says `token` came from a person on this widget's site."""
    if not token:
        return False
    data = urllib.parse.urlencode({"secret": secret, "response": token, "remoteip": ip or ""}).encode()
    try:
        with urllib.request.urlopen(VERIFY, data, timeout=8) as r:
            return bool(json.load(r).get("success"))
    except Exception:
        current_app.logger.exception("turnstile: couldn't verify")
        return False
