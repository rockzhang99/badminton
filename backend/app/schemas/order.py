from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class SlotItem(BaseModel):
    """下单时传入的单条时段选择"""
    site_id: int
    slot_id: int
    date: str


class CreateOrderRequest(BaseModel):
    shop_id: int
    date: str
    slots: list[SlotItem]
    idempotent_key: Optional[str] = None


class OrderSlotOut(BaseModel):
    id: int
    site_id: int
    site_name: str
    slot_id: int
    slot_name: str
    date: str
    price: int

    class Config:
        from_attributes = True


class OrderOut(BaseModel):
    id: int
    order_no: str
    shop_id: int
    date: str
    total_amount: int
    paid_amount: int
    status: str
    payment_method: Optional[str] = None
    remark: str
    created_at: datetime
    slots: list[OrderSlotOut] = []

    class Config:
        from_attributes = True


class OrderListOut(BaseModel):
    list: list[OrderOut]
    total: int


class ReservationOut(BaseModel):
    id: int
    order_id: int
    shop_id: int
    site_id: int
    site_name: str
    slot_id: int
    slot_name: str
    date: str
    price: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class WxPayParams(BaseModel):
    """微信支付预支付参数"""
    appId: str
    timeStamp: str
    nonceStr: str
    package: str
    signType: str
    paySign: str


class BalancePayRequest(BaseModel):
    order_id: int
