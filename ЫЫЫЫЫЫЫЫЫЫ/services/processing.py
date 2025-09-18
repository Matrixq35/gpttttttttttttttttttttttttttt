from aiogram.types import Message
from db.engine import async_session_maker
from db.models import TelegramUser
import sqlalchemy as sa

async def ensure_telegram_user(message: Message) -> TelegramUser:
    """
    Гарантирует, что TelegramUser существует в БД.
    """
    async with async_session_maker() as session:
        stmt = sa.select(TelegramUser).where(TelegramUser.telegram_id == message.from_user.id)
        user = (await session.execute(stmt)).scalar_one_or_none()
        if not user:
            user = TelegramUser(
                telegram_id=message.from_user.id,
                username=message.from_user.username
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)
    return user
