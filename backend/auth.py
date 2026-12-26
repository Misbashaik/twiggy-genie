
import os
import time
import hmac
import hashlib
import base64

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


# Use an environment variable in deployment
SECRET_KEY = os.getenv(
    "GENIE_SECRET_KEY",
    "development-secret-change-before-deployment"
)

security = HTTPBearer()


def create_access_token(user_id: str):
    """Generate a signed access token."""

    expiry = int(time.time()) + 3600

    payload = f"{user_id}|{expiry}"

    encoded_payload = base64.urlsafe_b64encode(
        payload.encode()
    ).decode().rstrip("=")

    signature = hmac.new(
        SECRET_KEY.encode(),
        encoded_payload.encode(),
        hashlib.sha256
    ).hexdigest()

    return f"{encoded_payload}.{signature}"


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Verify token and return authenticated user ID."""

    token = credentials.credentials

    try:
        encoded_payload, received_signature = token.split(".")

        expected_signature = hmac.new(
            SECRET_KEY.encode(),
            encoded_payload.encode(),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(
            received_signature,
            expected_signature
        ):
            raise ValueError("Invalid signature")

        padding = "=" * (-len(encoded_payload) % 4)

        payload = base64.urlsafe_b64decode(
            encoded_payload + padding
        ).decode()

        user_id, expiry = payload.rsplit("|", 1)

        if int(expiry) < int(time.time()):
            raise ValueError("Token expired")

        if not user_id:
            raise ValueError("Invalid user")

        return user_id

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token"
        )
