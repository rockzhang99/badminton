from datetime import datetime

from sqlalchemy import String, Integer, DateTime, Text, ForeignKey, func, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from ..core.database import Base


class OrderStatus(str, enum.Enum):
    PENDING = "pending"       # 待支付
    PAID = "paid"             # 已支付
    CANCELLED = "cancelled"   # 已取消
    REFUNDED = "refunded"     # 已退款
    COMPLETED = "completed"   # 已完成


class PaymentMethod(str, enum.Enum):
    WECHAT = "wechat"
    BALANCE = "balance"


class Order(Base):
    """订单"""
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_no: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id"))
    date: Mapped[str] = mapped_column(String(16))  # 2024-06-11
    total_amount: Mapped[int] = mapped_column(Integer)  # 总金额(分)
    paid_amount: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[OrderStatus] = mapped_column(
        SAEnum(OrderStatus), default=OrderStatus.PENDING
    )
    payment_method: Mapped[PaymentMethod | None] = mapped_column(
        SAEnum(PaymentMethod), nullable=True
    )
    wx_transaction_id: Mapped[str] = mapped_column(String(64), default="")
    idempotent_key: Mapped[str] = mapped_column(String(64), unique=True, default="")
    remark: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    slots: Mapped[list["OrderSlot"]] = relationship(back_populates="order", lazy="selectin")


class OrderSlot(Base):
    """订单中的单个时段预约"""
    __tablename__ = "order_slots"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), index=True)
    site_id: Mapped[int] = mapped_column(ForeignKey("sites.id"))
    site_name: Mapped[str] = mapped_column(String(64))
    slot_id: Mapped[int] = mapped_column(ForeignKey("time_slots.id"))
    slot_name: Mapped[str] = mapped_column(String(32))
    date: Mapped[str] = mapped_column(String(16))
    price: Mapped[int] = mapped_column(Integer)  # 单价(分)

    order: Mapped["Order"] = relationship(back_populates="slots")


class Reservation(Base):
    """预约记录（支付成功后生成）"""
    __tablename__ = "reservations"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), unique=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shops.id"))
    site_id: Mapped[int] = mapped_column(ForeignKey("sites.id"))
    site_name: Mapped[str] = mapped_column(String(64))
    slot_id: Mapped[int] = mapped_column(ForeignKey("time_slots.id"))
    slot_name: Mapped[str] = mapped_column(String(32))
    date: Mapped[str] = mapped_column(String(16))
    price: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(16), default="active")  # active / cancelled
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
