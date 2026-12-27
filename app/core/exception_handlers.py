from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.exceptions import AppException
from app.core.logger import get_logger

logger = get_logger(__name__)


async def app_exception_handler(request: Request, exc: AppException):
      logger.warning("%s | %s %s", exc.message, request.method, request.url.path)

      headers = {}
      if exc.status_code == 401:
            # Indique au client le schéma d'authentification attendu.
            headers["WWW-Authenticate"] = "Bearer"

      return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
            headers=headers,
      )

async def unexpected_exception_handler(request: Request, exc: Exception):
      logger.exception(
            "Unexpected error | Method: %s | Path: %s",
            request.method,
            request.url.path,
      )

      return JSONResponse(
            status_code=500,
            content={"detail": "An unexpected error occurred."},
      )