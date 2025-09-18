import httpx
from db.models import Fingerprint, Proxy
from utils.captcha import solve_captcha
from config import settings

BASE_URL = "https://api.grass.io"

async def _client_with_proxy_and_fp(proxy: Proxy, fingerprint: Fingerprint) -> httpx.AsyncClient:
    proxy_url = f"http://{proxy.host}:{proxy.port}"
    if proxy.username and proxy.password:
        proxy_url = f"http://{proxy.username}:{proxy.password}@{proxy.host}:{proxy.port}"

    headers = {
        "User-Agent": fingerprint.user_agent,
        "Content-Type": "application/json"
    }
    return httpx.AsyncClient(proxies=proxy_url, timeout=30, headers=headers)

async def send_otp(email: str, page: str, referral: str | None,
                   fingerprint: Fingerprint, proxy: Proxy) -> dict:
    """
    Первый шаг: отправка запроса /sendOtp.
    page = "register" или "login".
    """
    token = await solve_captcha()
    if not token:
        raise RuntimeError("Не удалось решить капчу")

    payload = {
        "email": email,
        "marketingEmailConsent": True,
        "page": page,
        "recaptchaToken": token,
        "referralCode": referral or "",
        "termsAccepted": True
    }

    async with await _client_with_proxy_and_fp(proxy, fingerprint) as client:
        r = await client.post(f"{BASE_URL}/sendOtp", json=payload)
        return r.json()

async def verify_otp(email: str, otp: str,
                     fingerprint: Fingerprint, proxy: Proxy) -> dict:
    """
    Второй шаг: подтверждение кода /verifyOtp.
    """
    payload = {"email": email, "otp": str(otp)}
    async with await _client_with_proxy_and_fp(proxy, fingerprint) as client:
        r = await client.post(f"{BASE_URL}/verifyOtp", json=payload)
        return r.json()
