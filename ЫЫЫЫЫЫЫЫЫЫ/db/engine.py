from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings

async_engine = create_async_engine(settings.DATABASE_URL, future=True, echo=False)
async_session_maker = sessionmaker(bind=async_engine, class_=AsyncSession, expire_on_commit=False)
