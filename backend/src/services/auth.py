from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pycore.core import get_logger

from src.config import settings
from src.db.models import User

logger = get_logger()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(user_id: int) -> str:
    expire = datetime.utcnow() + timedelta(hours=settings.jwt_expire_hours)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


async def authenticate_user(db: AsyncSession, username: str, password: str) -> User:
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()

    if not user:
        logger.warning("Login failed: user not found", username=username)
        raise ValueError("用户名或密码错误")

    if user.locked_until and user.locked_until > datetime.utcnow():
        remaining = int((user.locked_until - datetime.utcnow()).total_seconds() / 60)
        logger.warning("Login blocked: account locked", username=username, remaining_min=remaining)
        raise ValueError(f"账号已锁定，请 {remaining} 分钟后重试")

    if not verify_password(password, user.password_hash):
        user.failed_login_count = (user.failed_login_count or 0) + 1
        if user.failed_login_count >= 5:
            user.locked_until = datetime.utcnow() + timedelta(minutes=15)
            logger.warning("Account locked after 5 failures", username=username)
        await db.flush()
        raise ValueError("用户名或密码错误")

    user.failed_login_count = 0
    user.locked_until = None
    await db.flush()

    logger.info("Login success", user_id=user.id, username=username)
    return user
