from datetime import datetime, time

from sqlalchemy import String, Integer, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base


class Shop(Base):
    """门店（多门店支持）"""
    __tablename__ = "shops"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128))
    address: Mapped[str] = mapped_column(String(512))
    phone: Mapped[str] = mapped_column(String(20), default="")
    open_time: Mapped[str] = mapped_column(String(8), default="06:00")  # HH:MM
    close_time: Mapped[str] = mapped_column(String(8), default="23:00")
    description: Mapped[str] = mapped_column(Text, default="")
    facilities: Mapped[str] = mapped_column(String(512), default="")  # JSON 数组字符串
    tags: Mapped[str] = mapped_column(String(256), default="")  # JSON 数组字符串
    photos: Mapped[str] = mapped_column(Text, default="")  # JSON 数组字符串，相册URL
    longitude: Mapped[float] = mapped_column(default=0.0)
    latitude: Mapped[float] = mapped_column(default=0.0)
    is_active: Mapped[bool] = mapped_column(default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    sites: Mapped[list["Site"]] = relationship(back_populates="shop", lazy="selectin")


class Site(Base):
    """场地（每片羽毛球场地）"""
    __tablename__ = "sites"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id"), index=True)
    name: Mapped[str] = mapped_column(String(64))  # 1号场 / A场 等
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(default=True)

    shop: Mapped["Shop"] = relationship(back_populates="sites")


class TimeSlot(Base):
    """时段定义（如 18:00-19:00）"""
    __tablename__ = "time_slots"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(32))  # 18:00
    start_time: Mapped[str] = mapped_column(String(8))  # 18:00
    end_time: Mapped[str] = mapped_column(String(8))  # 19:00
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(default=True)
