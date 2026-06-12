"""
管理端 API（种子数据 + 门店管理 + 仪表盘）
需要管理员登录后才可访问。
POST /admin/login  →  获取管理员 token
"""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from pydantic import BaseModel

from ..core.database import get_db
from ..core.config import get_settings
from ..core.security import create_access_token, decode_access_token
from ..models.shop import Shop, Site, TimeSlot
from ..models.order import Order, Reservation
from ..schemas.common import BaseResponse

router = APIRouter(prefix="/admin", tags=["管理端"])

settings = get_settings()


# ==================== 管理员鉴权依赖 ====================

async def get_current_admin(authorization: str = Header(None)) -> str:
    """验证管理员 JWT token，返回管理员用户名"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="请先登录管理后台")
    token = authorization[7:]
    payload = decode_access_token(token)
    if not payload or not payload.get("is_admin"):
        raise HTTPException(status_code=401, detail="管理员凭证无效或已过期")
    return payload.get("sub", "")


# ==================== 管理员登录 ====================

class AdminLoginRequest(BaseModel):
    username: str
    password: str


@router.post("/login")
async def admin_login(req: AdminLoginRequest):
    """管理员登录，返回 JWT token"""
    if req.username != settings.ADMIN_USERNAME or req.password != settings.ADMIN_PASSWORD:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    token = create_access_token(
        data={"sub": req.username, "is_admin": True},
        expires_delta=timedelta(hours=12),
    )
    return BaseResponse(code=200, msg="登录成功", data={
        "token": token,
        "token_type": "bearer",
    })


# ==================== 需鉴权的管理接口 ====================

@router.post("/seed")
async def seed_data(
    db: AsyncSession = Depends(get_db),
    _admin: str = Depends(get_current_admin),
):
    """初始化种子数据：门店、场地、时段"""
    from ..core.database import engine, Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    count = await db.scalar(select(func.count()).select_from(Shop))
    if count and count > 0:
        return BaseResponse(code=200, msg="数据已存在，跳过", data={"shop_count": count})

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

    for i in range(1, 13):
        db.add(Site(shop_id=shop1.id, name=f"{i}号场", sort_order=i))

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

    for i in range(1, 9):
        db.add(Site(shop_id=shop2.id, name=f"{i}号场", sort_order=i))

    await db.flush()
    return BaseResponse(code=200, msg="初始化完成", data={
        "shops": 2,
        "slots": 13,
        "sites_total": 20,
    })


@router.post("/shops")
async def list_shops(
    db: AsyncSession = Depends(get_db),
    _admin: str = Depends(get_current_admin),
):
    """管理员视角门店列表（含全部字段）"""
    result = await db.execute(select(Shop).order_by(Shop.sort_order))
    return BaseResponse(code=200, data=[
        {
            "id": s.id,
            "name": s.name,
            "address": s.address,
            "phone": s.phone or "",
            "open_time": s.open_time,
            "close_time": s.close_time,
            "description": s.description or "",
            "facilities": s.facilities or "",
            "tags": s.tags or "",
            "longitude": s.longitude or 0.0,
            "latitude": s.latitude or 0.0,
            "is_active": s.is_active,
            "sort_order": s.sort_order,
            "site_count": len(s.sites),
        }
        for s in result.scalars().all()
    ])


# ---- 门店 CRUD Schema ----

class ShopCreateRequest(BaseModel):
    name: str
    address: str = ""
    phone: str = ""
    open_time: str = "08:00"
    close_time: str = "22:00"
    description: str = ""
    facilities: str = ""
    tags: str = ""
    longitude: float = 0.0
    latitude: float = 0.0
    sort_order: int = 0


class ShopUpdateRequest(BaseModel):
    shop_id: int
    name: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    open_time: Optional[str] = None
    close_time: Optional[str] = None
    description: Optional[str] = None
    facilities: Optional[str] = None
    tags: Optional[str] = None
    longitude: Optional[float] = None
    latitude: Optional[float] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class ShopIdReq(BaseModel):
    shop_id: int


@router.post("/shop/create")
async def create_shop(
    req: ShopCreateRequest,
    db: AsyncSession = Depends(get_db),
    _admin: str = Depends(get_current_admin),
):
    """新增门店"""
    shop = Shop(
        name=req.name,
        address=req.address,
        phone=req.phone,
        open_time=req.open_time,
        close_time=req.close_time,
        description=req.description,
        facilities=req.facilities,
        tags=req.tags,
        longitude=req.longitude,
        latitude=req.latitude,
        sort_order=req.sort_order,
    )
    db.add(shop)
    await db.flush()
    return BaseResponse(code=200, msg="创建成功", data={"id": shop.id})


@router.post("/shop/update")
async def update_shop(
    req: ShopUpdateRequest,
    db: AsyncSession = Depends(get_db),
    _admin: str = Depends(get_current_admin),
):
    """更新门店"""
    # 从请求体中取 shop_id
    raw_data = req.model_dump(exclude_none=True)
    shop_id = raw_data.pop("shop_id", None)
    if not shop_id:
        raise HTTPException(status_code=400, detail="缺少 shop_id")

    shop = await db.get(Shop, shop_id)
    if not shop:
        raise HTTPException(status_code=404, detail="门店不存在")

    for key, value in raw_data.items():
        if hasattr(shop, key):
            setattr(shop, key, value)

    await db.flush()
    return BaseResponse(code=200, msg="更新成功")


@router.post("/shop/delete")
async def delete_shop(
    req: ShopIdReq,
    db: AsyncSession = Depends(get_db),
    _admin: str = Depends(get_current_admin),
):
    """删除门店"""
    shop = await db.get(Shop, req.shop_id)
    if not shop:
        raise HTTPException(status_code=404, detail="门店不存在")
    await db.delete(shop)
    await db.flush()
    return BaseResponse(code=200, msg="删除成功")


@router.post("/dashboard")
async def dashboard(
    db: AsyncSession = Depends(get_db),
    _admin: str = Depends(get_current_admin),
):
    """简易仪表盘"""
    from ..models.user import User
    users = await db.scalar(select(func.count()).select_from(User))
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
