from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_db
from ..api.dependencies import get_required_user, get_current_user
from ..models.user import User
from ..models.shop import Shop, Site
from ..models.order import Order, Reservation, OrderStatus
from ..models.feedback import Feedback
from ..schemas.common import (
    BaseResponse, WxLoginRequest, UserInfoUpdate,
    ShopIdRequest, ShopIdDateRequest, OrderIdRequest,
    OrderListRequest, ReserveIdRequest, FeedbackRequest,
)
from ..schemas.shop import ShopOut, ShopSimple
from ..schemas.order import CreateOrderRequest, OrderOut, BalancePayRequest
from ..services.user import get_or_create_user_by_wx_openid, update_user_info, make_login_response
from ..services.payment import get_wx_openid, generate_wx_prepay_params
from ..services.reservation import get_site_reserve_matrix, get_week_surplus
from ..services.order import create_order, pay_by_balance, cancel_order, get_order_list

router = APIRouter(prefix="/wx", tags=["微信端"])


# ---------- 登录 ----------

@router.post("/login")
async def wx_login(req: WxLoginRequest, db: AsyncSession = Depends(get_db)):
    """微信小程序登录"""
    try:
        openid = await get_wx_openid(req.code)
    except ValueError as e:
        return BaseResponse(code=500, msg=str(e), data=None)

    user = await get_or_create_user_by_wx_openid(db, openid)
    resp = make_login_response(user)
    return BaseResponse(code=200, msg="登录成功", data=resp)


@router.post("/get/wx/id")
async def get_wx_id(user: User = Depends(get_required_user)):
    """获取当前用户 openid"""
    return BaseResponse(code=200, data={"openid": user.wx_openid})


# ---------- 用户 ----------

@router.post("/get/user/info")
async def get_user_info(user: User = Depends(get_required_user)):
    """获取用户资料"""
    from ..schemas.user import UserOut
    return BaseResponse(code=200, data=UserOut.model_validate(user).model_dump())


@router.post("/update/user/info")
async def update_user(req: UserInfoUpdate, user: User = Depends(get_required_user), db: AsyncSession = Depends(get_db)):
    """更新用户资料"""
    await update_user_info(db, user, req.model_dump(exclude_none=True))
    from ..schemas.user import UserOut
    return BaseResponse(code=200, data=UserOut.model_validate(user).model_dump())


# ---------- 协议 ----------

@router.post("/get/agreement/about")
async def get_agreement():
    """获取协议与关于我们"""
    return BaseResponse(code=200, data={
        "agreement": {
            "user_agreement": "用户协议内容...",
            "privacy_policy": "隐私政策内容...",
        },
        "about": {
            "name": "星羽暗夜",
            "name_en": "Dark Night",
            "version": "1.0.0",
            "description": "羽毛球场地预订平台，让每一次挥拍都值得期待",
        },
    })


# ---------- 门店（多门店） ----------

@router.post("/get/shops")
async def get_shops(db: AsyncSession = Depends(get_db)):
    """获取所有门店列表"""
    result = await db.execute(
        select(Shop).where(Shop.is_active == True).order_by(Shop.sort_order)
    )
    shops = result.scalars().all()
    return BaseResponse(code=200, data=[ShopSimple.model_validate(s).model_dump() for s in shops])


@router.post("/get/shop/detail")
async def get_shop_detail(
    req: ShopIdRequest,
    db: AsyncSession = Depends(get_db),
    user: User | None = Depends(get_current_user),
):
    """获取门店详情（无需登录）"""
    shop = await db.get(Shop, req.shop_id)
    if not shop or not shop.is_active:
        return BaseResponse(code=500, msg="门店不存在", data=None)

    sites_result = await db.execute(
        select(Site).where(Site.shop_id == req.shop_id, Site.is_active == True).order_by(Site.sort_order)
    )
    sites = sites_result.scalars().all()

    data = ShopOut.model_validate(shop).model_dump()
    data["sites"] = [{"id": s.id, "name": s.name} for s in sites]
    return BaseResponse(code=200, data=data)


@router.post("/get/shop/surplus/count")
async def get_shop_surplus_count(
    req: ShopIdRequest,
    user: User | None = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取每日剩余量（首页周条，无需登录）"""
    week_data = await get_week_surplus(db, req.shop_id)

    # 已登录时更新用户最后使用的门店
    if user:
        user.last_shop_id = req.shop_id
        await db.flush()

    return BaseResponse(code=200, data=week_data)


# ---------- 排期 ----------

@router.post("/recently/reserve")
async def recently_reserve(
    req: ShopIdRequest,
    user: User | None = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """近期可订概览（首页一周卡片，无需登录）"""
    week_data = await get_week_surplus(db, req.shop_id)
    return BaseResponse(code=200, data=week_data)


@router.post("/get/site/reserve")
async def get_site_reserve(
    req: ShopIdDateRequest,
    user: User | None = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """场地×时间矩阵（无需登录）"""
    matrix = await get_site_reserve_matrix(db, req.shop_id, req.date)
    return BaseResponse(code=200, data=matrix)


# ---------- 订单 ----------

@router.post("/add/order")
async def add_order(
    req: CreateOrderRequest,
    user: User = Depends(get_required_user),
    db: AsyncSession = Depends(get_db),
):
    """创建订单"""
    try:
        order = await create_order(
            db, user, req.shop_id, req.date, req.slots, req.idempotent_key
        )
    except ValueError as e:
        return BaseResponse(code=500, msg=str(e), data=None)

    return BaseResponse(code=200, msg="下单成功", data={
        "order_no": order.order_no,
        "order_id": order.id,
        "total_amount": order.total_amount,
    })


@router.post("/get/order/list")
async def get_orders(
    req: OrderListRequest,
    user: User = Depends(get_required_user),
    db: AsyncSession = Depends(get_db),
):
    """订单列表"""
    result = await get_order_list(db, user.id, req.status, req.page, req.page_size)
    list_data = [OrderOut.model_validate(o).model_dump() for o in result["list"]]
    return BaseResponse(code=200, data={
        "list": list_data,
        "total": result["total"],
    })


@router.post("/get/order/detail")
async def get_order_detail(
    req: OrderIdRequest,
    user: User = Depends(get_required_user),
    db: AsyncSession = Depends(get_db),
):
    """订单详情"""
    order = await db.get(Order, req.order_id)
    if not order or order.user_id != user.id:
        return BaseResponse(code=500, msg="订单不存在", data=None)
    return BaseResponse(code=200, data=OrderOut.model_validate(order).model_dump())


@router.post("/get/order/status")
async def get_order_status(
    req: OrderIdRequest,
    user: User = Depends(get_required_user),
    db: AsyncSession = Depends(get_db),
):
    """支付状态轮询"""
    order = await db.get(Order, req.order_id)
    if not order or order.user_id != user.id:
        return BaseResponse(code=500, msg="订单不存在", data=None)
    return BaseResponse(code=200, data={
        "order_no": order.order_no,
        "status": order.status.value,
    })


@router.post("/cancel/order")
async def cancel_user_order(
    req: OrderIdRequest,
    user: User = Depends(get_required_user),
    db: AsyncSession = Depends(get_db),
):
    """取消 / 退款"""
    order = await db.get(Order, req.order_id)
    if not order or order.user_id != user.id:
        return BaseResponse(code=500, msg="订单不存在", data=None)

    try:
        await cancel_order(db, user, order)
    except ValueError as e:
        return BaseResponse(code=500, msg=str(e), data=None)

    return BaseResponse(code=200, msg="操作成功", data=OrderOut.model_validate(order).model_dump())


# ---------- 支付 ----------

@router.post("/pay")
async def wx_pay(
    req: OrderIdRequest,
    user: User = Depends(get_required_user),
    db: AsyncSession = Depends(get_db),
):
    """微信支付——返回预支付参数"""
    order = await db.get(Order, req.order_id)
    if not order or order.user_id != user.id:
        return BaseResponse(code=500, msg="订单不存在", data=None)
    if order.status != OrderStatus.PENDING:
        return BaseResponse(code=500, msg="订单状态不可支付", data=None)

    params = generate_wx_prepay_params(order.order_no, order.total_amount, user.wx_openid or "")
    return BaseResponse(code=200, data=params)


@router.post("/balance/pay")
async def balance_pay(
    req: BalancePayRequest,
    user: User = Depends(get_required_user),
    db: AsyncSession = Depends(get_db),
):
    """储值余额支付"""
    order = await db.get(Order, req.order_id)
    if not order or order.user_id != user.id:
        return BaseResponse(code=500, msg="订单不存在", data=None)

    try:
        await pay_by_balance(db, user, order)
    except ValueError as e:
        return BaseResponse(code=500, msg=str(e), data=None)

    return BaseResponse(code=200, msg="支付成功", data=OrderOut.model_validate(order).model_dump())


# ---------- 预约 ----------

@router.post("/get/my/reserve/list")
async def get_my_reservation_list(
    user: User = Depends(get_required_user),
    db: AsyncSession = Depends(get_db),
):
    """我的预约列表"""
    result = await db.execute(
        select(Reservation)
        .where(Reservation.user_id == user.id, Reservation.status == "active")
        .order_by(Reservation.date.desc(), Reservation.created_at.desc())
    )
    reservations = result.scalars().all()
    return BaseResponse(code=200, data=[
        {
            "id": r.id,
            "order_id": r.order_id,
            "shop_id": r.shop_id,
            "site_id": r.site_id,
            "site_name": r.site_name,
            "slot_id": r.slot_id,
            "slot_name": r.slot_name,
            "date": r.date,
            "price": r.price,
            "created_at": r.created_at.isoformat(),
        }
        for r in reservations
    ])


@router.post("/get/reserve/detail")
async def get_reserve_detail(
    req: ReserveIdRequest,
    user: User = Depends(get_required_user),
    db: AsyncSession = Depends(get_db),
):
    """预约详情"""
    reservation = await db.get(Reservation, req.reserve_id)
    if not reservation or reservation.user_id != user.id:
        return BaseResponse(code=500, msg="预约不存在", data=None)
    return BaseResponse(code=200, data={
        "id": reservation.id,
        "order_id": reservation.order_id,
        "shop_id": reservation.shop_id,
        "site_id": reservation.site_id,
        "site_name": reservation.site_name,
        "slot_id": reservation.slot_id,
        "slot_name": reservation.slot_name,
        "date": reservation.date,
        "price": reservation.price,
        "status": reservation.status,
        "created_at": reservation.created_at.isoformat(),
    })


# ---------- 反馈 ----------

@router.post("/add/feedback")
async def add_feedback(
    req: FeedbackRequest,
    user: User = Depends(get_required_user),
    db: AsyncSession = Depends(get_db),
):
    """提交意见反馈"""
    fb = Feedback(
        user_id=user.id,
        content=req.content,
        images=req.images,
        contact=req.contact,
    )
    db.add(fb)
    await db.flush()
    return BaseResponse(code=200, msg="感谢反馈！")
