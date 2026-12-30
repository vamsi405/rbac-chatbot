from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import JWT_SECRET, TOKEN_MINUTES
from app.db import pool

bearer = HTTPBearer()
# Checked when a username does not exist, so both failures take similar time.
DUMMY_HASH = bcrypt.hashpw(b"dummy-password", bcrypt.gensalt()).decode()


def login(username: str, password: str) -> str:
    with pool.connection() as conn:
        row = conn.execute("SELECT * FROM get_login(%s)", (username,)).fetchone()
    stored = row[1] if row else DUMMY_HASH
    secret = password.encode()
    # bcrypt accepts at most 72 bytes
    if len(secret) > 72 or not bcrypt.checkpw(secret, stored.encode()) or not row:
        raise HTTPException(401, "Wrong username or password")
    user_id, _, role, dept = row
    return jwt.encode(
        {
            "sub": str(user_id),
            "role": role,
            "dept": dept,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTES),
        },
        JWT_SECRET,
        algorithm="HS256",
    )


def current_user(cred: HTTPAuthorizationCredentials = Depends(bearer)) -> dict:
    try:
        return jwt.decode(
            cred.credentials,
            JWT_SECRET,
            algorithms=["HS256"],
            options={"require": ["exp", "sub", "role", "dept"]},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token")
