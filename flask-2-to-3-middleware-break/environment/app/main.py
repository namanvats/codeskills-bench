"""Entry point used by the production launcher."""

from app.app_factory import create_app


def run():
    app = create_app()
    app.run()
