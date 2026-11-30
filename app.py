"""A small status API used to demonstrate containerization and CI/CD."""

import os
import platform
import socket
from datetime import datetime, timezone

from flask import Flask, jsonify

APP_VERSION = os.getenv("APP_VERSION", "dev")
START_TIME = datetime.now(timezone.utc)


def create_app() -> Flask:
    """Application factory, so tests can create a fresh app instance."""
    app = Flask(__name__)

    @app.get("/")
    def index():
        return jsonify(
            message="Hello from a containerized Flask app",
            version=APP_VERSION,
            endpoints=["/health", "/info"],
        )

    @app.get("/health")
    def health():
        # Used by the Docker HEALTHCHECK and the CI smoke test
        return jsonify(status="ok"), 200

    @app.get("/info")
    def info():
        uptime = datetime.now(timezone.utc) - START_TIME
        return jsonify(
            version=APP_VERSION,
            hostname=socket.gethostname(),
            python=platform.python_version(),
            uptime_seconds=int(uptime.total_seconds()),
            environment=os.getenv("APP_ENV", "development"),
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
