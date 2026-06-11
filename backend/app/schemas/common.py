from pydantic import BaseModel, Field
from typing import Optional, Any


class BaseResponse(BaseModel):
    code: int = 200
    msg: str = "success"
    data: Any = None


class PaginatedData(BaseModel):
    list: list
    total: int
    page: int
    page_size: int


class PhoneCodeRequest(BaseModel):
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$")


class PhoneLoginRequest(BaseModel):
    phone: str
    code: str


class WxLoginRequest(BaseModel):
    code: str


class UserInfoUpdate(BaseModel):
    nickname: Optional[str] = None
    avatar: Optional[str] = None
    gender: Optional[int] = None
    birthday: Optional[str] = None


class IdempotentMixin(BaseModel):
    """幂等键，防止重复下单"""
    idempotent_key: Optional[str] = None


# ---------- 通用请求体（前端 POST JSON body） ----------

class ShopIdRequest(BaseModel):
    shop_id: int


class ShopIdDateRequest(BaseModel):
    shop_id: int
    date: str


class OrderIdRequest(BaseModel):
    order_id: int


class OrderListRequest(BaseModel):
    status: Optional[str] = None
    page: int = 1
    page_size: int = 20


class ReserveIdRequest(BaseModel):
    reserve_id: int


class FeedbackRequest(BaseModel):
    content: str
    images: str = ""
    contact: str = ""
