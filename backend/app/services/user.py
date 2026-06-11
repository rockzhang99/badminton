import random
import uuid
from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.security import hash_password, verify_password, create_access_token
from ..models.user import User
from ..schemas.user import UserOut


async def get_or_create_user_by_phone(db: AsyncSession, phone: str) -> User:
    result = await db.execute(select(User).where(User.phone == phone))
    user = result.scalar_one_or_none()
    if user is None:
        user = User(
            phone=phone,
            nickname=f"球友{phone[-4:]}",
        )
        db.add(user)
        await db.flush()
    return user


async def get_or_create_user_by_wx_openid(db: AsyncSession, openid: str) -> User:
    result = await db.execute(select(User).where(User.wx_openid == openid))
    user = result.scalar_one_or_none()
    if user is None:
        user = User(
            wx_openid=openid,
            nickname=f"球友{openid[-4:]}",
        )
        db.add(user)
        await db.flush()
    return user


async def update_user_info(db: AsyncSession, user: User, data: dict) -> User:
    update_data = {k: v for k, v in data.items() if v is not None}
    if update_data:
        await db.execute(
            update(User).where(User.id == user.id).values(**update_data)
        )
        await db.flush()
        await db.refresh(user)
    return user


def make_login_response(user: User) -> dict:
    token = create_access_token({"sub": str(user.id), "ouid": user.ouid})
    return {
        "token": token,
        "user": UserOut.model_validate(user).model_dump(),
    }


# 模拟短信验证码存储（生产应该用 Redis）
_phone_codes: dict[str, str] = {}


def generate_phone_code(phone: str) -> str:
    code = f"{random.randint(100000, 999999)}"
    _phone_codes[phone] = code
    # TODO: 实际发送短信
    print(f"[SMS] 发送验证码到 {phone}: {code}")
    return code


def verify_phone_code(phone: str, code: str) -> bool:
    stored = _phone_codes.get(phone)
    if stored and stored == code:
        del _phone_codes[phone]
        return True
    # 开发环境下 888888 为万能验证码
    if code == "888888":
        _phone_codes.pop(phone, None)
        return True
    return False
