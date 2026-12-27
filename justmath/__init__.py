"""justmath.abrampierce.com: the Just Math landing page with the real app as a playable demo
(/demo, built by justmath's scripts/export-demo.sh), and the App Store listing's privacy and
support pages. /support has the feedback form: Turnstile-checked, then emailed to him
through the portfolio's mail account (www/routes.py send_mail)."""
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

from flask import Flask, current_app, jsonify, redirect, request, send_from_directory
from werkzeug.middleware.proxy_fix import ProxyFix

from www.config import Config
from www.routes import send_mail, too_many

HERE = Path(__file__).parent
PAGES, STATIC, DEMO = HERE / "pages", HERE / "static", HERE / "demo"
HTML = {"Content-Type": "text/html; charset=utf-8"}

# Cloudflare Turnstile, widget "Just Math" for justmath.abrampierce.com. The site key is public.
# The secret comes from .env; unset, it's Cloudflare's always-pass test secret, which only
# works with the test site key, so the live form refuses everything until it is set.
TS_SITE = os.environ.get("TURNSTILE_SITE_KEY", "0x4AAAAAAHDaksomjdBmN0WC")
TS_SECRET = os.environ.get("TURNSTILE_SECRET", "1x0000000000000000000000000000000AA")
TS_VERIFY = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
NOTES_PER_HOUR = 5


def human(token, ip):
    """True if Turnstile says this token came from a person on this site."""
    if not token:
        return False
    data = urllib.parse.urlencode({"secret": TS_SECRET, "response": token, "remoteip": ip or ""}).encode()
    try:
        with urllib.request.urlopen(TS_VERIFY, data, timeout=8) as r:
            return bool(json.load(r).get("success"))
    except Exception:
        current_app.logger.exception("turnstile: couldn't verify")
        return False


def deliver(message, email, level):
    cfg = current_app.config
    body = f"{message}\n\nLevel: {level or '(not given)'}\nFrom: {email or '(no email given)'}"
    if not cfg["MAIL_USERNAME"]:
        # no mail account (running locally): keep it in a file
        os.makedirs(current_app.instance_path, exist_ok=True)
        with open(os.path.join(current_app.instance_path, "justmath-feedback.txt"), "a") as f:
            f.write(body + "\n---\n")
        return
    first = " ".join(message.split())[:60]
    send_mail(cfg["CONTACT_TO"] or cfg["MAIL_USERNAME"], f"Just Math: {first}", body, reply_to=email or None)


def create_app():
    # instance/ is the portfolio's, the volume that survives a rebuild
    app = Flask(__name__, static_folder=None, instance_path=str(HERE.parent / "instance"))
    app.config.from_object(Config)
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)   # nginx's one hop

    def page(name):
        return (PAGES / f"{name}.html").read_text().replace("{{TURNSTILE_SITE_KEY}}", TS_SITE), 200, HTML

    @app.route("/")
    def index():
        return page("home")

    # the App Store listing's required pages
    @app.route("/privacy")
    def privacy():
        return page("privacy")

    @app.route("/support")
    def support():
        return page("support")

    @app.post("/feedback")
    def feedback():
        form = request.form
        if form.get("website"):            # hidden from people, so only bots fill it
            return jsonify(ok=True)
        message = form.get("message", "").strip()[:5000]
        email = form.get("email", "").strip()[:200]
        level = " ".join(form.get("level", "").split())[:100]
        if not message:
            return jsonify(ok=False, error="Write something first."), 400
        if not human(form.get("cf-turnstile-response"), request.remote_addr):
            return jsonify(ok=False, error="Couldn't check you're a person. Reload and try again?"), 400
        if too_many("jm-feedback", NOTES_PER_HOUR, request.remote_addr):
            return jsonify(ok=False, error="That's a lot. Try again in a bit?"), 429
        try:
            deliver(message, email, level)
        except Exception:
            current_app.logger.exception("justmath feedback: couldn't send")
            return jsonify(ok=False, error="It didn't send. Try again later?"), 500
        return jsonify(ok=True)

    @app.route("/pages/<any('common.css', 'common.js'):name>")
    def shared(name):
        return send_from_directory(PAGES, name, max_age=300)

    @app.route("/static/<path:name>")
    def static_file(name):
        return send_from_directory(STATIC, name, max_age=86400)

    @app.route("/demo")
    def demo_slash():
        return redirect("/demo/")

    @app.route("/demo/")
    @app.route("/demo/<path:name>")
    def demo(name="index.html"):
        # the app is one page; anything that isn't a file is the app
        if not (DEMO / name).is_file():
            name = "index.html"
        return send_from_directory(DEMO, name, max_age=0 if name == "index.html" else 86400)

    @app.errorhandler(404)
    def not_found(_):
        return redirect("/")

    return app
