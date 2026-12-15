
from fastapi import FastAPI

from app.api import incidents, hospitals, routing
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="RoadAid API",
    description="Explainable Trauma-Capability Routing System",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
