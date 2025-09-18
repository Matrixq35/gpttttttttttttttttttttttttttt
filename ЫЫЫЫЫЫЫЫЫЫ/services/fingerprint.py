import random
import json
from db.models import Fingerprint
from db.engine import async_session_maker

# Simple realistic UA list (expand as needed)
BASE_USER_AGENTS = [
    # some example UAs
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{ver}.0.{build}.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_{minor}_{patch}) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/{safari_ver}.1 Safari/605.1.15",
]

def _gen_user_agent():
    pattern = random.choice(BASE_USER_AGENTS)
    ver = random.randint(90, 118)
    build = random.randint(1000, 6000)
    minor = random.randint(0, 15)
    patch = random.randint(0, 9)
    safari_ver = random.randint(12, 18)
    return pattern.format(ver=ver, build=build, minor=minor, patch=patch, safari_ver=safari_ver)

def _gen_tls_fingerprint():
    # Very simple fake tls fingerprint generator (string). For production you may use real TLS fingerprints.
    return f"Chrome_{random.randint(100,999)}_TLS_{random.randint(1000,9999)}"

async def generate_fingerprint():
    ua = _gen_user_agent()
    tls = _gen_tls_fingerprint()
    other = {
        "platform": "Win32" if "Windows" in ua else "MacIntel",
        "fonts": ["Arial", "Times New Roman", "Roboto"],
    }
    fp = Fingerprint(user_agent=ua, tls_fingerprint=tls, other_data=other)
    # Save to DB
    async with async_session_maker() as session:
        session.add(fp)
        await session.commit()
        await session.refresh(fp)
    return fp
