import os


class Config:
    SECRET_KEY = "dev"

    # The contact form (the cabin's mailbox) emails each note through this SMTP
    # account. Gmail works with an app password: https://myaccount.google.com/apppasswords
    # With MAIL_USERNAME unset, notes are saved to instance/messages.jsonl instead.
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")
    CONTACT_TO = os.environ.get("CONTACT_TO")  # where notes go; defaults to MAIL_USERNAME

    # Cloudflare Turnstile on the contact form, widget "abrampierce.com". The site key
    # is public; the secret comes from .env. Unset (running locally), notes go
    # through unchecked, with the honeypot and the rate limit still in the way.
    CONTACT_TURNSTILE_SITE_KEY = os.environ.get("CONTACT_TURNSTILE_SITE_KEY", "0x4AAAAAAHDpIHRRAp-pGWNi")
    CONTACT_TURNSTILE_SECRET = os.environ.get("CONTACT_TURNSTILE_SECRET")

    # /visits, the notes on who's been by (www/visits.py), asks for this
    # password (any username). Unset, the page isn't there at all.
    VISITS_PASSWORD = os.environ.get("VISITS_PASSWORD")
