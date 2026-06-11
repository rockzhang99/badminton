import uuid
from datetime import datetime

from sqlalchemy import String, Boolean, Integer, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ouid: Mapped[str] = mapped_column(String(64), unique=True, default=lambda: uuid.uuid4().hex[:16])
    phone: Mapped[str] = mapped_column(String(20), unique=True, nullable=True)
    nickname: Mapped[str] = mapped_column(String(64), default="球友")
    avatar: Mapped[str] = mapped_column(String(512), default="")
    gender: Mapped[int] = mapped_column(Integer, default=0)  # 0:未知 1:男 2:女
    birthday: Mapped[str] = mapped_column(String(16), default="")
    wx_openid: Mapped[str] = mapped_column(String(128), unique=True, nullable=True)
    wx_unionid: Mapped[str] = mapped_column(String(128), nullable=True)
    balance: Mapped[int] = mapped_column(Integer, default=0)  # 储值余额(分)
    total_plays: Mapped[int] = mapped_column(Integer, default=0)  # 打球总次数
    total_duration: Mapped[int] = mapped_column(Integer, default=0)  # 打球总时长(小时)
    total_days: Mapped[int] = mapped_column(Integer, default=0)  # 打球天数
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # 默认门店 ID（最后使用的门店）
    last_shop_id: Mapped[int] = mapped_column(Integer, nullable=True)
