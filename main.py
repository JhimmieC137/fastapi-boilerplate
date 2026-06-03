import uvicorn
from core.settings import app
from core.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "core.settings:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        workers=settings.WORKERS
    )
