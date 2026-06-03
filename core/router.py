import time
from datetime import datetime
from fastapi import APIRouter

# Register your service routers here, e.g.:
# from services.example.router import router as example_router

router = APIRouter(prefix="/api/v1")


@router.get("/health", tags=["Health"])
async def health_check():
    start = time.time()
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "totalTimeTaken": f"{time.time() - start:.4f}s",
        "version": "1.0.0",
        "api_prefix": "/api/v1",
    }


# router.include_router(example_router)

__all__ = ["router"]
