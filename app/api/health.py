from fastapi import APIRouter, Request
from ..models.health import LivenessProbe


def health_router():
    router = APIRouter(prefix="/health", tags=["Monitoring"])

    @router.get("/alive", response_model=LivenessProbe)
    def is_alive(request: Request):

        alive = {
            "status": "OK",
            "version": request.app.version
        }

        return alive

    return router