from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from core.config import settings

password_hasher = PasswordHash.recommended()
DUMMY_HASH = password_hasher.hash("dummy-password")


@dataclass(frozen=True)
class TokenClaims:
    user_id: int
    token_version: int


def create_token(
    user_id: int, token_type: str, lifetime: timedelta, token_version: int
) -> str:
    payload = {
        "sub": str(user_id),
        "type": token_type,
        "ver": token_version,
        "exp": datetime.now(timezone.utc) + lifetime,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def decode_token(token: str, token_type: str) -> TokenClaims | None:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=["HS256"],
            options={"require": ["sub", "exp"]},
        )
        if payload.get("type") != token_type:
            return None
        return TokenClaims(int(payload["sub"]), int(payload.get("ver", 0)))
    except (jwt.InvalidTokenError, ValueError):
        return None
