
from fastapi import FastAPI

from app.api import incidents, hospitals, routing


app = FastAPI(
    title="RoadAid API",
    description="Explainable Trauma-Capability Routing System",
    version="1.0.0",
)

app.include_router(
    incidents.router,
    prefix="/api/v1",
)

app.include_router(
    hospitals.router,
    prefix="/api/v1",
)

app.include_router(
    routing.router,
    prefix="/api/v1",
)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "RoadAid API",
    }
