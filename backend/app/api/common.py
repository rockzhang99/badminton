import os
import uuid
import aiofiles

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_db
from ..core.config import get_settings
from ..models.shop import TimeSlot
from ..schemas.common import (
    PhoneCodeRequest, PhoneLoginRequest, BaseResponse,
)
from ..schemas.user import LoginResponse
from ..services.user import (
    generate_phone_code, verify_phone_code,
    get_or_create_user_by_phone, make_login_response,
)

router = APIRouter(prefix="/common", tags=["公共"])
settings = get_settings()


@router.post("/get-phone-code")
async def send_phone_code(req: PhoneCodeRequest):
    """发送短信验证码"""
    generate_phone_code(req.phone)
    return BaseResponse(code=200, msg="验证码已发送", data=None)


@router.post("/phone-code-login")
async def phone_code_login(req: PhoneLoginRequest, db: AsyncSession = Depends(get_db)):
    """验证码登录"""
    if not verify_phone_code(req.phone, req.code):
        return BaseResponse(code=500, msg="验证码错误", data=None)

    user = await get_or_create_user_by_phone(db, req.phone)
    resp = make_login_response(user)
    return BaseResponse(code=200, msg="登录成功", data=resp)


@router.post("/get/enum")
async def get_enum(db: AsyncSession = Depends(get_db)):
    """获取时间枚举（时段列表）"""
    result = await db.execute(
        select(TimeSlot).where(TimeSlot.is_active == True).order_by(TimeSlot.sort_order)
    )
    slots = result.scalars().all()
    return BaseResponse(code=200, data={
        "time_enum": [
            {
                "id": s.id,
                "name": s.name,
                "start_time": s.start_time,
                "end_time": s.end_time,
            }
            for s in slots
        ]
    })


@router.post("/upload/avatar")
async def upload_avatar(file: UploadFile = File(...)):
    """上传头像"""
    return await _handle_upload(file, "avatars")


@router.post("/upload/photo")
async def upload_photo(file: UploadFile = File(...)):
    """上传图片"""
    return await _handle_upload(file, "photos")


async def _handle_upload(file: UploadFile, subdir: str):
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else "jpg"
    if ext not in ("jpg", "jpeg", "png", "gif", "webp"):
        raise HTTPException(400, "不支持的文件格式")
    if file.size and file.size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(400, "文件过大")

    filename = f"{uuid.uuid4().hex}.{ext}"
    upload_dir = os.path.join(settings.UPLOAD_DIR, subdir)
    os.makedirs(upload_dir, exist_ok=True)

    filepath = os.path.join(upload_dir, filename)
    async with aiofiles.open(filepath, "wb") as f:
        content = await file.read()
        await f.write(content)

    url = f"/uploads/{subdir}/{filename}"
    return BaseResponse(code=200, data={"url": url})
