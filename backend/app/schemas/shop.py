from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ShopOut(BaseModel):
    id: int
    name: str
    address: str
    phone: str
    open_time: str
    close_time: str
    description: str
    facilities: str
    tags: str
    photos: str
    longitude: float
    latitude: float

    class Config:
        from_attributes = True


class ShopSimple(BaseModel):
    id: int
    name: str
    address: str
    open_time: str
    close_time: str

    class Config:
        from_attributes = True


class SiteOut(BaseModel):
    id: int
    shop_id: int
    name: str
    sort_order: int

    class Config:
        from_attributes = True


class TimeSlotOut(BaseModel):
    id: int
    name: str
    start_time: str
    end_time: str
    sort_order: int

    class Config:
        from_attributes = True


class SiteSlotItem(BaseModel):
    """场地×时段矩阵中的一格"""
    site_id: int
    site_name: str
    slot_id: int
    slot_name: str
    price: int  # 分
    booked: bool  # 是否已订
    order_id: Optional[int] = None


class DailySurplus(BaseModel):
    date: str
    total_sites: int
    available: int  # 可订数
    booked: int    # 已订数
