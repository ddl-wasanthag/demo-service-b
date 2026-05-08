"""
Service B — middle of the chain, also the target of the bi-directional leg.

Call flow:  A → B → C → B

GET /          status check
GET /hello     called by A: calls Service C, returns combined response
GET /ping      called by C (bi-directional leg): responds without calling back to C
"""

import os
import requests
import uvicorn
from fastapi import FastAPI, HTTPException, Header
from typing import Annotated, Optional

app = FastAPI(title="Service B")

SERVICE_TOKEN = os.environ["SERVICE_TOKEN"]
SERVICE_C_URL = os.environ["SERVICE_C_URL"]   # vanity URL of Service C
VERIFY_SSL    = os.environ.get("VERIFY_SSL", "true").lower() != "false"

_IDENTITY_TOKEN_URL = "http://localhost:8899/access-token"


def get_proxy_headers() -> dict:
    try:
        r = requests.get(_IDENTITY_TOKEN_URL, timeout=5)
        r.raise_for_status()
        token = r.text.strip()
        if token:
            return {"Authorization": f"Bearer {token}"}
    except Exception:
        pass
    return {"X-Domino-Api-Key": SERVICE_TOKEN}


def verify_token(x_service_token: Annotated[Optional[str], Header()] = None):
    if x_service_token != SERVICE_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid or missing X-Service-Token")


def call_service(url: str, path: str) -> dict:
    headers = {
        **get_proxy_headers(),
        "X-Service-Token": SERVICE_TOKEN,
    }
    response = requests.get(f"{url}{path}", headers=headers, timeout=10, verify=VERIFY_SSL)
    response.raise_for_status()
    return response.json()


@app.get("/")
def root():
    return {"service": "B", "status": "ok"}


@app.get("/hello")
def hello(x_service_token: Annotated[Optional[str], Header()] = None):
    """Called by A. Calls C, then returns the full chain response."""
    verify_token(x_service_token)
    try:
        c_response = call_service(SERVICE_C_URL, "/hello")
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Could not reach Service C: {e}")

    return {
        "from": "B",
        "message": "Hello from B",
        "downstream": c_response,
    }


@app.get("/ping")
def ping(x_service_token: Annotated[Optional[str], Header()] = None):
    """Called by C (bi-directional leg). Responds without calling back to C."""
    verify_token(x_service_token)
    return {
        "from": "B",
        "message": "Pong from B — bi-directional leg complete",
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8888)))
