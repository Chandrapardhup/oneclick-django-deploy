import logging
from django.db import connections
from django.db.utils import OperationalError
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

logger = logging.getLogger("api")


@api_view(["GET"])
def home(request):
    return Response({"status": "Vachesanu ra Bulloda "})


@api_view(["GET"])
def health(request):
    """Health check endpoint verifying database connectivity."""
    db_ok = True
    try:
        connections["default"].cursor().execute("SELECT 1")
    except OperationalError as exc:
        logger.error("Database health check failed: %s", exc)
        db_ok = False

    payload = {
        "status": "healthy" if db_ok else "unhealthy",
        "database": "connected" if db_ok else "disconnected",
    }
    return Response(
        payload,
        status=status.HTTP_200_OK if db_ok else status.HTTP_503_SERVICE_UNAVAILABLE,
    )
