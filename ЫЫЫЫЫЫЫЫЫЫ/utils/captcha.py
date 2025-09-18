import asyncio
from twocaptcha import TwoCaptcha
from config import settings

solver = TwoCaptcha(settings.TWOCAPTCHA_API_KEY)

SITEKEY = "0x4AAAAAABlfL-m2jw53nwb9"
PAGEURL = "https://app.grass.io/"

async def solve_captcha(timeout: int = 120) -> str | None:
    """
    Решает Cloudflare Turnstile через 2Captcha.
    """
    loop = asyncio.get_running_loop()
    try:
        def _sync_solve():
            return solver.turnstile(sitekey=SITEKEY, url=PAGEURL)

        res = await loop.run_in_executor(None, _sync_solve)
        if isinstance(res, dict) and "code" in res:
            return res.get("code")
        if isinstance(res, dict) and "token" in res:
            return res.get("token")
        if isinstance(res, str):
            return res
    except Exception as e:
        return None
    return None
