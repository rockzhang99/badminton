from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class UserOut(BaseModel):
    ouid: str
    phone: Optional[str] = None
    nickname: str
    avatar: str
    gender: int
    birthday: str
    balance: int
    total_plays: int
    total_duration: int
    total_days: int
    last_shop_id: Optional[int] = None

    class Config:
        from_attributes = True


class UserSimple(BaseModel):
    ouid: str
    nickname: str
    avatar: str


class LoginResponse(BaseModel):
    token: str
    user: UserOut
