from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pycore.api import success_response

from src.db.session import get_db
from src.api.deps import get_current_user
from src.db.models import User
from src.models.auth import LoginRequest, UserInfo
from src.services.auth import authenticate_user, create_access_token

router = APIRouter(prefix="/api/v1/auth", tags=["认证"])


@router.post("/login")
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    try:
        user = await authenticate_user(db, body.username, body.password)
    except ValueError as e:
        return JSONResponse(
            status_code=401,
            content={"success": False, "error": str(e), "error_code": "UNAUTHORIZED"},
        )

    token = create_access_token(user.id)
    return success_response(data={
        "token": token,
        "user": UserInfo(id=user.id, username=user.username, role=user.role).model_dump(),
    })


@router.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return success_response(data=UserInfo(
        id=current_user.id,
        username=current_user.username,
        role=current_user.role,
    ).model_dump())
