from aiogram import Router
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command

from aiogram import Router, F

from db.engine import async_session_maker
from db.models import TelegramUser
import sqlalchemy as sa

router = Router()

def accounts_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Обновить", callback_data="accounts:refresh")],
            [InlineKeyboardButton(text="➕ Добавить аккаунты", callback_data="accounts:add_section")]
        ]
    )

@router.message(Command("start"))
async def cmd_start(message: Message):
    # ensure user exists in DB
    async with async_session_maker() as session:
        stmt = sa.select(TelegramUser).where(TelegramUser.telegram_id == message.from_user.id)
        res = (await session.execute(stmt)).scalar_one_or_none()
        if res is None:
            new = TelegramUser(telegram_id=message.from_user.id, username=message.from_user.username)
            session.add(new)
            await session.commit()

    await message.answer(
        "Добро пожаловать! Выберите раздел:",
        reply_markup=accounts_keyboard()
    )
