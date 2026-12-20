
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import incidents, hospitals, routing
from app.websocket import router as websocket_router


app = FastAPI(
    title="RoadAid API",
    description="Explainable Trauma-Capability Routing System",
    version="1.0.0",
)


frontend_url = os.getenv(
    "FRONTEND_URL",
    "http://localhost:5173",
)

allowed_origins = [
    "http://localhost:5173",
]

if frontend_url not in allowed_origins:
    allowed_origins.append(frontend_url)


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(incidents.router, prefix="/api/v1")
app.include_router(hospitals.router, prefix="/api/v1")
app.include_router(routing.router, prefix="/api/v1")
app.include_router(websocket_router.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "RoadAid API",
    }
