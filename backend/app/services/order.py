import uuid
from datetime import datetime

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.user import User
from ..models.shop import Site, TimeSlot
from ..models.order import Order, OrderSlot, Reservation, OrderStatus, PaymentMethod
from ..schemas.order import SlotItem


async def create_order(
    db: AsyncSession,
    user: User,
    shop_id: int,
    date: str,
    slots: list[SlotItem],
    idempotent_key: str | None = None,
) -> Order:
    """创建订单：服务端核价 + 幂等 + 防超卖"""

    # 幂等检查
    if idempotent_key:
        existing = await db.execute(
            select(Order).where(Order.idempotent_key == idempotent_key)
        )
        if existing.scalar_one_or_none():
            raise ValueError("重复下单")

    # 服务端核价：查每条时段价格
    order_slots: list[OrderSlot] = []
    total_amount = 0

    # 获取 site 和 slot 信息
    for item in slots:
        # 验证场地属于该门店
        site = await db.get(Site, item.site_id)
        if site is None or site.shop_id != shop_id:
            raise ValueError(f"场地 {item.site_id} 不属于该门店")

        slot = await db.get(TimeSlot, item.slot_id)
        if slot is None:
            raise ValueError(f"时段 {item.slot_id} 不存在")

        # 检查是否已被预订（防超卖）
        existing_res = await db.execute(
            select(Reservation).where(
                Reservation.shop_id == shop_id,
                Reservation.site_id == item.site_id,
                Reservation.slot_id == item.slot_id,
                Reservation.date == date,
                Reservation.status == "active",
            )
        )
        if existing_res.scalar_one_or_none():
            raise ValueError(f"{site.name} {slot.name} 已被预订")

        # 核价
        price = _price_for_slot(slot.start_time)
        total_amount += price

        order_slots.append(OrderSlot(
            site_id=item.site_id,
            site_name=site.name,
            slot_id=item.slot_id,
            slot_name=slot.name,
            date=date,
            price=price,
        ))

    # 创建订单
    order = Order(
        order_no=_generate_order_no(),
        user_id=user.id,
        shop_id=shop_id,
        date=date,
        total_amount=total_amount,
        status=OrderStatus.PENDING,
        idempotent_key=idempotent_key or uuid.uuid4().hex,
    )
    db.add(order)
    await db.flush()

    for os in order_slots:
        os.order_id = order.id
        db.add(os)

    await db.flush()
    await db.refresh(order)
    return order


async def pay_by_balance(
    db: AsyncSession, user: User, order: Order
) -> Order:
    """储值余额支付"""
    if order.status != OrderStatus.PENDING:
        raise ValueError("订单状态不可支付")

    if user.balance < order.total_amount:
        raise ValueError("余额不足")

    # 扣款
    user.balance -= order.total_amount
    order.paid_amount = order.total_amount
    order.status = OrderStatus.PAID
    order.payment_method = PaymentMethod.BALANCE

    # 生成预约记录
    await _create_reservations(db, order)

    return order


async def cancel_order(
    db: AsyncSession, user: User, order: Order
) -> Order:
    """取消订单 / 退款"""
    if order.user_id != user.id:
        raise ValueError("无权操作此订单")
    if order.status == OrderStatus.CANCELLED:
        raise ValueError("订单已取消")
    if order.status == OrderStatus.REFUNDED:
        raise ValueError("订单已退款")

    if order.status == OrderStatus.PENDING:
        # 待支付直接取消
        order.status = OrderStatus.CANCELLED
    elif order.status == OrderStatus.PAID:
        # 已支付 → 退款
        if order.payment_method == PaymentMethod.BALANCE:
            user.balance += order.paid_amount
        order.status = OrderStatus.REFUNDED
        # 取消预约记录
        await db.execute(
            select(Reservation).where(
                Reservation.order_id == order.id
            )
        )
        result = await db.execute(
            select(Reservation).where(Reservation.order_id == order.id)
        )
        for res in result.scalars().all():
            res.status = "cancelled"

    return order


async def _create_reservations(db: AsyncSession, order: Order):
    """支付成功后为每个时段创建预约记录"""
    for slot in order.slots:
        reservation = Reservation(
            order_id=order.id,
            user_id=order.user_id,
            shop_id=order.shop_id,
            site_id=slot.site_id,
            site_name=slot.site_name,
            slot_id=slot.slot_id,
            slot_name=slot.slot_name,
            date=slot.date,
            price=slot.price,
        )
        db.add(reservation)

    # 更新用户运动统计
    user = await db.get(User, order.user_id)
    if user:
        user.total_plays += len(order.slots)
        user.total_duration += len(order.slots)  # 每个时段算1小时
        user.total_days += 1


async def get_order_list(
    db: AsyncSession, user_id: int, status: str | None = None, page: int = 1, page_size: int = 20
) -> dict:
    query = select(Order).where(Order.user_id == user_id)
    if status:
        query = query.where(Order.status == status)
    query = query.order_by(Order.created_at.desc())

    total = await db.scalar(select(func.count()).select_from(query.subquery()))
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    orders = result.scalars().all()

    return {"list": orders, "total": total, "page": page, "page_size": page_size}


def _price_for_slot(start_time: str) -> int:
    hour = int(start_time.split(":")[0])
    if 18 <= hour < 22:
        return 5000
    elif 6 <= hour < 12:
        return 3000
    return 4000


def _generate_order_no() -> str:
    now = datetime.now()
    return f"DN{now.strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"
