from fastapi import FastAPI
from .api.health import health_router
from .api.v1.tasks import tasks_router


def create_app():
    app = FastAPI(
        title="TaskForge",
        description="Project and Task Management API",
        version="0.1.0",
    )

    app.include_router(router = health_router())
    app.include_router(router = tasks_router())

    return app

