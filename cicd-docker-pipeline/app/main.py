"""Small status API used to demonstrate a container CI/CD pipeline."""
import os
import platform
import socket
import time

from flask import Flask, jsonify

START_TIME = time.time()
VERSION = os.getenv("APP_VERSION", "dev")


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/health")
    def health():
        # Used by Docker HEALTHCHECK and Kubernetes probes.
        return jsonify(status="ok")

    @app.get("/api/info")
    def info():
        return jsonify(
            app="status-api",
            version=VERSION,
            hostname=socket.gethostname(),
            python=platform.python_version(),
            uptime_seconds=round(time.time() - START_TIME, 1),
        )

    return app


app = create_app()
