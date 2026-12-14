
from fastapi import FastAPI

app = FastAPI(
    title="RoadAid API",
    description="Explainable Trauma-Capability Routing System",
    version="1.0.0",
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "RoadAid API",
    }
