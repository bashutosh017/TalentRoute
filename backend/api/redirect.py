"""Forward /api/redirect to the Go redirect service (only one port is public)."""
import os
from http.client import HTTPConnection, HTTPException as HTTPClientError
from urllib.parse import urlsplit

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

router = APIRouter(prefix="/api/redirect", tags=["Redirect"])
SERVICE_URL = os.getenv("REDIRECT_SERVICE_URL", "http://127.0.0.1:3002")


@router.get("")
def redirect_to_platform(request: Request):
    target = urlsplit(SERVICE_URL)
    connection = HTTPConnection(target.hostname, target.port, timeout=5)
    try:
        connection.request("GET", f"/api/redirect?{request.url.query}")
        response = connection.getresponse()  # does not follow the redirect
        location = response.getheader("Location")
        if response.status == 302 and location:
            return RedirectResponse(location, status_code=302)
        raise HTTPException(status_code=400, detail="Invalid redirect request.")
    except (OSError, HTTPClientError) as exc:
        raise HTTPException(status_code=502, detail="Redirect service unavailable.") from exc
    finally:
        connection.close()
