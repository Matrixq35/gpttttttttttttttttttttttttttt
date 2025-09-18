import httpx
from db.engine import async_session_maker
from db.models import Proxy
import sqlalchemy as sa
from config import settings
from pathlib import Path
import asyncio

async def ensure_proxies_in_db(proxy_file_path: str):
    """
    Reads proxy.txt (format host:port or host:port:user:pass per line)
    and populates DB with unique proxies if not already present.
    Does not mark them as taken.
    """
    p = Path(proxy_file_path)
    if not p.exists():
        return
    lines = [l.strip() for l in p.read_text(encoding='utf-8', errors='ignore').splitlines() if l.strip()]
    async with async_session_maker() as session:
        for ln in lines:
            parts = ln.split(":")
            if len(parts) < 2:
                continue
            host = parts[0]
            port = int(parts[1])
            username = parts[2] if len(parts) >= 3 else None
            password = parts[3] if len(parts) >= 4 else None
            stmt = sa.select(Proxy).where(Proxy.host == host, Proxy.port == port)
            existing = (await session.execute(stmt)).scalar_one_or_none()
            if existing is None:
                session.add(Proxy(host=host, port=port, username=username, password=password, is_taken=False))
        await session.commit()

async def _test_proxy(proxy: Proxy, timeout: int = 10) -> bool:
    # try a lightweight request via proxy to google.com
    proxy_url = f"http://{proxy.host}:{proxy.port}"
    if proxy.username and proxy.password:
        proxy_url = f"http://{proxy.username}:{proxy.password}@{proxy.host}:{proxy.port}"
    try:
        async with httpx.AsyncClient(proxies=proxy_url, timeout=timeout) as client:
            r = await client.get("https://www.google.com", follow_redirects=True)
            return r.status_code == 200
    except Exception:
        return False

async def get_working_proxy_for_user(user_id: int) -> Proxy | None:
    """
    Gets the first available proxy with is_taken=False, tests it, marks is_taken=True and returns it.
    If proxy fails the test, removes/isn't returned and continues to next.
    """
    async with async_session_maker() as session:
        while True:
            stmt = sa.select(Proxy).where(Proxy.is_taken == False).limit(1).with_for_update(skip_locked=True)
            res = (await session.execute(stmt)).scalar_one_or_none()
            if res is None:
                return None
            proxy = res
            # test
            ok = await _test_proxy(proxy)
            if not ok:
                # delete or mark - we'll delete from DB to avoid reuse
                await session.delete(proxy)
                await session.commit()
                continue
            # mark taken
            proxy.is_taken = True
            await session.commit()
            await session.refresh(proxy)
            return proxy
