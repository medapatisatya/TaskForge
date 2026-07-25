from fastapi import FastAPI
from .api.health import health_router


def create_app():
    app = FastAPI(
        title="TaskForge",
        description="Project and Task Management API",
        version="0.1.0",
    )

    app.include_router(router = health_router())

    return app

