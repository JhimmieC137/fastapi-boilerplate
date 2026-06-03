import os
from typing import List
from fastapi import FastAPI, Request, Depends, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware import Middleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from core.router import router
from core.config import settings
from core.sentry import init_sentry

init_sentry()

from core.exceptions import CustomException
from core.dependencies import Logging, engine
from core.middlewares import AuthenticationMiddleware, AuthBackend


def init_routers(app: FastAPI) -> None:
    app.include_router(router)


def init_health_checks(app: FastAPI) -> None:
    from sqlalchemy import text
    from core.dependencies import get_db

    @app.get("/health", tags=["Health"])
    async def health():
        return {
            "status": "healthy",
            "service": settings.PROJECT_NAME,
            "version": settings.PROJECT_VERSION,
            "environment": settings.ENVIRONMENT,
        }

    @app.get("/health/ready", tags=["Health"])
    async def health_ready():
        try:
            db = next(get_db())
            db.execute(text("SELECT 1"))
            db_status = "connected"
        except Exception as e:
            db_status = f"disconnected: {str(e)}"
        return {
            "status": "ready" if db_status == "connected" else "not_ready",
            "database": db_status,
            "service": settings.PROJECT_NAME,
        }


def init_listeners(app: FastAPI) -> None:
    @app.on_event("startup")
    async def startup_event():
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"Starting {settings.PROJECT_NAME} v{settings.PROJECT_VERSION}")
        logger.info(f"Environment: {settings.ENVIRONMENT}")
        logger.info(f"API Prefix: {settings.API_PREFIX}")

    @app.exception_handler(CustomException)
    async def custom_exception_handler(request: Request, exc: CustomException):
        return JSONResponse(
            status_code=exc.code,
            content={"code": exc.code, "message": exc.message},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        errors = exc.errors()
        if errors:
            first_error = errors[0]
            field = first_error.get("loc", ["unknown"])[-1]
            msg = first_error.get("msg", "invalid")
            friendly_field = str(field).replace("_", " ").capitalize()
            clean_message = f"Validation failed: {friendly_field} field {msg.replace('field required', 'is required')}"
        else:
            clean_message = "Invalid data provided."

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"status": "error", "code": "422", "message": clean_message, "data": None},
        )


def on_auth_error(request: Request, exc: Exception):
    status_code, error_code, message = 401, None, str(exc)
    if isinstance(exc, CustomException):
        status_code = int(exc.code)
        error_code = exc.error_code
        message = exc.message
    return JSONResponse(
        status_code=status_code,
        content={"error_code": error_code, "message": message},
    )


def make_middleware() -> List[Middleware]:
    return [
        Middleware(
            CORSMiddleware,
            allow_origins=settings.CORS_ORIGINS,
            allow_origin_regex=settings.CORS_ORIGIN_REGEX,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        ),
        Middleware(
            AuthenticationMiddleware,
            backend=AuthBackend(),
            on_error=on_auth_error,
        ),
    ]


def init_static_files(app: FastAPI) -> None:
    if os.path.exists("static"):
        app.mount("/static", StaticFiles(directory="static"), name="static")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        description=settings.PROJECT_DESCRIPTION,
        version=settings.PROJECT_VERSION,
        docs_url="/docs" if settings.SHOW_DOCS else None,
        redoc_url="/redoc" if settings.SHOW_DOCS else None,
        openapi_url="/openapi.json" if settings.SHOW_DOCS else None,
        dependencies=[Depends(Logging)],
        middleware=make_middleware(),
    )

    init_routers(app)
    init_health_checks(app)
    init_listeners(app)
    init_static_files(app)

    return app


app = create_app()
