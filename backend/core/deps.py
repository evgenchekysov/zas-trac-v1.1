from fastapi import (
    Security,
    HTTPException,
    Request,
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from supabase import create_client

from core.config import settings


security = HTTPBearer()

supabase = create_client(
    settings.SUPABASE_URL,
    settings.SUPABASE_ANON_KEY,
)


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Security(security),
) -> str:

    token = credentials.credentials

    try:
        res = supabase.auth.get_user(token)

        if not res or not res.user:
            raise HTTPException(
                status_code=401,
                detail="Unauthorized",
            )

        return res.user.id

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )


def get_optional_user_id(
    request: Request,
) -> str | None:

    auth = request.headers.get("Authorization")

    try:
        if not auth:
            return None

        if not auth.startswith("Bearer "):
            return None

        token = auth.replace("Bearer ", "")

        res = supabase.auth.get_user(token)

        if not res or not res.user:
            return None

        return res.user.id

    except Exception as e:
        return None