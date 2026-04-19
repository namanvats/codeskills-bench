"""Route handlers."""

from flask import Flask, jsonify


def register_routes(app: Flask) -> None:
    @app.get("/")
    def root():
        return jsonify({"service": app.config.get("SERVICE_NAME", "unknown")})

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    @app.get("/widgets/<int:widget_id>")
    def get_widget(widget_id: int):
        return jsonify({"widget_id": widget_id, "ok": True})
