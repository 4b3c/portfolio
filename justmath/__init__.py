"""justmath.abrampierce.com: the Just Math landing page with the real app as a playable demo
(/demo, built by justmath's scripts/export-demo.sh), and the App Store listing's privacy and
support pages. /a, /b and /c are the three landing designs he is choosing between; / shows one."""
from pathlib import Path

from flask import Flask, redirect, send_from_directory

HERE = Path(__file__).parent
PAGES, STATIC, DEMO = HERE / "pages", HERE / "static", HERE / "demo"
HOME = "a"
HTML = {"Content-Type": "text/html; charset=utf-8"}


def create_app():
    app = Flask(__name__, static_folder=None)

    def page(name):
        return (PAGES / f"{name}.html").read_text(), 200, HTML

    @app.route("/")
    def index():
        return page(HOME)

    @app.route("/<any(a, b, c):name>")
    def landing(name):
        return page(name)

    # the App Store listing's required pages
    @app.route("/privacy")
    def privacy():
        return page("privacy")

    @app.route("/support")
    def support():
        return page("support")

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
