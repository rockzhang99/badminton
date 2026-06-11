from datetime import datetime, timedelta

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.shop import Shop, Site, TimeSlot
from ..models.order import Order, OrderSlot, Reservation, OrderStatus


async def get_site_reserve_matrix(
    db: AsyncSession, shop_id: int, date: str
) -> dict:
    """获取场地×时段矩阵：每片场地的每个时段价格和是否已订"""
    # 获取该门店所有场地
    sites_result = await db.execute(
        select(Site).where(Site.shop_id == shop_id, Site.is_active == True).order_by(Site.sort_order)
    )
    sites = sites_result.scalars().all()

    # 获取所有时段
    slots_result = await db.execute(
        select(TimeSlot).where(TimeSlot.is_active == True).order_by(TimeSlot.sort_order)
    )
    slots = slots_result.scalars().all()

    # 获取当天已支付的预约（已占用）
    reservations_result = await db.execute(
        select(Reservation).where(
            Reservation.shop_id == shop_id,
            Reservation.date == date,
            Reservation.status == "active",
        )
    )
    reservations = reservations_result.scalars().all()
    booked_set = {(r.site_id, r.slot_id) for r in reservations}

    # 组装矩阵
    matrix = []
    for slot in slots:
        slot_data = {
            "slot_id": slot.id,
            "slot_name": slot.name,
            "start_time": slot.start_time,
            "end_time": slot.end_time,
            "sites": [],
        }
        for site in sites:
            is_booked = (site.id, slot.id) in booked_set
            slot_data["sites"].append({
                "site_id": site.id,
                "site_name": site.name,
                "price": _get_price_for_slot(slot.start_time),  # 服务端定价
                "booked": is_booked,
            })
        matrix.append(slot_data)

    return {
        "date": date,
        "shop_id": shop_id,
        "sites": [{"id": s.id, "name": s.name} for s in sites],
        "matrix": matrix,
    }


def _get_price_for_slot(start_time: str) -> int:
    """根据时段定价(分)，高峰期更贵。可替换为数据库查询"""
    hour = int(start_time.split(":")[0])
    if 18 <= hour < 20:
        return 5000  # 50元
    elif 20 <= hour < 22:
        return 5000
    elif 6 <= hour < 12:
        return 3000  # 30元
    else:
        return 4000  # 40元


async def get_daily_surplus(db: AsyncSession, shop_id: int, date: str) -> dict:
    """获取某天剩余可订量"""
    sites_count = await db.scalar(
        select(func.count()).select_from(Site).where(
            Site.shop_id == shop_id, Site.is_active == True
        )
    )
    slots_count = await db.scalar(
        select(func.count()).select_from(TimeSlot).where(TimeSlot.is_active == True)
    )
    total = sites_count * slots_count

    booked = await db.scalar(
        select(func.count()).select_from(Reservation).where(
            Reservation.shop_id == shop_id,
            Reservation.date == date,
            Reservation.status == "active",
        )
    )

    return {
        "date": date,
        "total_sites": total,
        "available": total - booked,
        "booked": booked,
    }


async def get_week_surplus(db: AsyncSession, shop_id: int) -> list[dict]:
    """获取未来一周每天剩余量（首页周条）"""
    today = datetime.now().date()
    result = []
    for i in range(7):
        date_str = (today + timedelta(days=i)).isoformat()
        surplus = await get_daily_surplus(db, shop_id, date_str)
        # 添加星期几
        weekday_map = ["一", "二", "三", "四", "五", "六", "日"]
        w = (today + timedelta(days=i)).weekday()
        surplus["weekday"] = f"周{weekday_map[w]}"
        surplus["is_today"] = i == 0
        result.append(surplus)
    return result



