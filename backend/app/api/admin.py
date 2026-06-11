"""
管理端 API（种子数据 + 门店管理）
简化版管理，用于初始化数据和后台操作。
"""
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_db
from ..models.shop import Shop, Site, TimeSlot
from ..models.order import Order, Reservation
from ..schemas.common import BaseResponse

router = APIRouter(prefix="/admin", tags=["管理端"])


@router.post("/seed")
async def seed_data(db: AsyncSession = Depends(get_db)):
    """初始化种子数据：门店、场地、时段"""
    from ..core.database import engine, Base

    # 创建表
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # 检查是否已有数据
    count = await db.scalar(select(func.count()).select_from(Shop))
    if count and count > 0:
        return BaseResponse(code=200, msg="数据已存在，跳过", data={"shop_count": count})

    # 创建时段
    slots = [
        TimeSlot(name="08:00", start_time="08:00", end_time="09:00", sort_order=1),
        TimeSlot(name="09:00", start_time="09:00", end_time="10:00", sort_order=2),
        TimeSlot(name="10:00", start_time="10:00", end_time="11:00", sort_order=3),
        TimeSlot(name="11:00", start_time="11:00", end_time="12:00", sort_order=4),
        TimeSlot(name="14:00", start_time="14:00", end_time="15:00", sort_order=5),
        TimeSlot(name="15:00", start_time="15:00", end_time="16:00", sort_order=6),
        TimeSlot(name="16:00", start_time="16:00", end_time="17:00", sort_order=7),
        TimeSlot(name="17:00", start_time="17:00", end_time="18:00", sort_order=8),
        TimeSlot(name="18:00", start_time="18:00", end_time="19:00", sort_order=9),
        TimeSlot(name="19:00", start_time="19:00", end_time="20:00", sort_order=10),
        TimeSlot(name="20:00", start_time="20:00", end_time="21:00", sort_order=11),
        TimeSlot(name="21:00", start_time="21:00", end_time="22:00", sort_order=12),
        TimeSlot(name="22:00", start_time="22:00", end_time="23:00", sort_order=13),
    ]
    for s in slots:
        db.add(s)

    # 创建门店 1
    shop1 = Shop(
        name="星羽暗夜 · 中心球馆",
        address="深圳市南山区科技园南路 88 号",
        phone="0755-88888888",
        open_time="08:00",
        close_time="23:00",
        description="星羽暗夜旗舰球馆，12 片专业级羽毛球场地，配备独立淋浴间、休息区及免费停车。",
        facilities='["淋浴间","休息区","免费停车","球拍租赁","WiFi","空调"]',
        tags='["专业场地","交通便利","环境舒适"]',
        photos='[]',
        longitude=113.9526,
        latitude=22.5370,
        sort_order=1,
    )
    db.add(shop1)
    await db.flush()

    # 门店 1 的场地
    for i in range(1, 13):
        db.add(Site(shop_id=shop1.id, name=f"{i}号场", sort_order=i))

    # 创建门店 2
    shop2 = Shop(
        name="星羽暗夜 · 宝安分馆",
        address="深圳市宝安区西乡大道 168 号",
        phone="0755-99999999",
        open_time="09:00",
        close_time="22:00",
        description="宝安区羽毛球爱好者的聚集地，8 片标准场地，氛围热烈。",
        facilities='["淋浴间","休息区","WiFi","空调"]',
        tags='["价格实惠","社区球馆"]',
        photos='[]',
        longitude=113.8670,
        latitude=22.5760,
        sort_order=2,
    )
    db.add(shop2)
    await db.flush()

    # 门店 2 的场地
    for i in range(1, 9):
        db.add(Site(shop_id=shop2.id, name=f"{i}号场", sort_order=i))

    await db.flush()
    return BaseResponse(code=200, msg="初始化完成", data={
        "shops": 2,
        "slots": 13,
        "sites_total": 20,
    })


@router.post("/shops")
async def list_shops(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Shop).order_by(Shop.sort_order))
    return BaseResponse(code=200, data=[
        {"id": s.id, "name": s.name, "address": s.address,
         "open_time": s.open_time, "close_time": s.close_time}
        for s in result.scalars().all()
    ])


@router.post("/dashboard")
async def dashboard(db: AsyncSession = Depends(get_db)):
    """简易仪表盘"""
    users = await db.scalar(select(func.count()).select_from(Shop))
    shops = await db.scalar(select(func.count()).select_from(Shop))
    orders = await db.scalar(select(func.count()).select_from(Order))
    revenue = await db.scalar(
        select(func.coalesce(func.sum(Order.paid_amount), 0)).where(
            Order.status.in_(["paid", "completed"])
        )
    )
    return BaseResponse(code=200, data={
        "users": users,
        "shops": shops,
        "orders": orders,
        "revenue": revenue,  # 分
    })
