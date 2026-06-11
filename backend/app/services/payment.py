import time
import hashlib
import uuid

from ..core.config import get_settings

settings = get_settings()


def generate_wx_prepay_params(order_no: str, total_amount: int, openid: str) -> dict:
    """
    生成微信支付预支付参数（小程序 JSAPI）。
    此为模拟实现，生产环境需调用微信支付 API v3。
    """
    # TODO: 实际调用微信支付统一下单接口
    # https://api.mch.weixin.qq.com/v3/pay/transactions/jsapi
    timestamp = str(int(time.time()))
    nonce_str = uuid.uuid4().hex[:32]

    return {
        "appId": settings.WX_APP_ID,
        "timeStamp": timestamp,
        "nonceStr": nonce_str,
        "package": f"prepay_id=wx{timestamp}{nonce_str[:16]}",
        "signType": "RSA",
        "paySign": _mock_sign(timestamp, nonce_str),
    }


def _mock_sign(timestamp: str, nonce_str: str) -> str:
    """模拟签名（生产替换为真实 RSA 签名）"""
    raw = f"appId={settings.WX_APP_ID}&nonceStr={nonce_str}&package=prepay_id=mock&signType=RSA&timeStamp={timestamp}&key={settings.WX_MCH_KEY}"
    return hashlib.md5(raw.encode()).hexdigest().upper()


async def get_wx_openid(code: str) -> str:
    """通过小程序 code 换取 openid"""
    import httpx
    url = "https://api.weixin.qq.com/sns/jscode2session"
    params = {
        "appid": settings.WX_APP_ID,
        "secret": settings.WX_APP_SECRET,
        "js_code": code,
        "grant_type": "authorization_code",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params)
        data = resp.json()
        openid = data.get("openid")
        if not openid:
            raise ValueError(f"微信登录失败: {data.get('errmsg', '未知错误')}")
        return openid
