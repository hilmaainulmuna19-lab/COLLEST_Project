"""
COLLEST - aplikasi Flask (API + penyaji file frontend).

Jalankan:   python app.py       (lalu buka http://localhost:5000)
"""
import logging

from flask import Flask, jsonify, request, send_from_directory

from config import Config
from database import ping
from errors import ApiError, register_error_handlers
from routes import register_blueprints
from serialization import CollestJSONProvider

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

MUTATING = {"POST", "PUT", "PATCH", "DELETE"}


def create_app(config_overrides=None):
    Config.validate()
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    if config_overrides:
        app.config.update(config_overrides)
    app.json = CollestJSONProvider(app)

    register_error_handlers(app)
    register_blueprints(app)

    @app.before_request
    def _require_json_for_writes():
        # Menahan CSRF: form lintas situs tidak bisa mengirim application/json.
        if request.path.startswith("/api/") and request.method in MUTATING and request.content_length:
            if not request.is_json:
                raise ApiError(415, "Content-Type harus application/json.")

    @app.after_request
    def _headers(resp):
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Cache-Control"] = "no-store" if (app.debug or request.path.startswith("/api/")) else resp.headers.get("Cache-Control", "no-cache")
        origin = request.headers.get("Origin")
        if origin and origin in app.config["CORS_ORIGINS"]:
            resp.headers["Access-Control-Allow-Origin"] = origin
            resp.headers["Access-Control-Allow-Credentials"] = "true"
            resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
            resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
            resp.headers["Vary"] = "Origin"
        return resp

    @app.route("/api/health")
    def health():
        ping()
        return jsonify({"data": {"status": "ok", "database": "connected"}})

    @app.route("/api/<path:_rest>", methods=["OPTIONS"])
    def _preflight(_rest):
        return ("", 204)

    # --- Penyaji file frontend (HTML/CSS/JS/assets), pengganti server.js ---
    @app.route("/", defaults={"path": "index.html"})
    @app.route("/<path:path>")
    def frontend(path):
        if path.startswith("api/"):
            raise ApiError(404, "Alamat API tidak ditemukan.")
        root = app.config["FRONTEND_DIR"]
        if not root.exists():
            raise ApiError(404, f"Folder frontend tidak ditemukan: {root}")
        return send_from_directory(root, path)

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)
