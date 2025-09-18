from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from db.engine import async_session_maker
from db.models import TelegramUser, GrassAccount
import sqlalchemy as sa
from services.processing import process_accounts_lines

router = Router()

class AddAccountsStates(StatesGroup):
    waiting_for_input = State()

class AddExistingStates(StatesGroup):
    waiting_for_input = State()

def main_accounts_kb():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Обновить", callback_data="accounts:refresh")],
            [InlineKeyboardButton(text="➕ Добавить аккаунты", callback_data="accounts:add_section")]
        ]
    )

@router.callback_query(F.data.startswith("accounts:"))
async def accounts_callbacks(query: CallbackQuery, state: FSMContext):
    action = query.data.split(":")[1]
    if action == "refresh":
        # fetch counts and sum
        async with async_session_maker() as session:
            stmt_user = sa.select(TelegramUser).where(TelegramUser.telegram_id == query.from_user.id)
            user = (await session.execute(stmt_user)).scalar_one_or_none()
            if not user:
                await query.message.edit_text("Пользователь не найден в БД.", reply_markup=None)
                await query.answer()
                return
            stmt = sa.select(
                sa.func.count(GrassAccount.id),
                sa.func.coalesce(sa.func.sum(GrassAccount.points), 0)
            ).where(GrassAccount.owner_id == user.id)
            cnt, total = (await session.execute(stmt)).one()
        text = f"Количество добавленных аккаунтов: {cnt}\nОбщее количество поинтов: {float(total):.2f}"
        await query.message.edit_text(text, reply_markup=main_accounts_kb())
        await query.answer()
    elif action == "add_section":
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton("📝 Регистрация аккаунтов", callback_data="add:register")],
            [InlineKeyboardButton("📥 Добавить существующий аккаунт", callback_data="add:existing")]
        ])
        await query.message.answer(
            "Выберите способ добавления. Вы можете отправить текст (каждая строка — аккаунт) или .txt файл.",
            reply_markup=kb
        )
        await query.answer()

@router.callback_query(F.data.startswith("add:"))
async def add_callbacks(query: CallbackQuery, state: FSMContext):
    kind = query.data.split(":")[1]
    if kind == "register":
        await state.set_state(AddAccountsStates.waiting_for_input)
        await query.message.answer(
            "Ожидаю данные для регистрации.\nФормат: email:password:referral_code (referral_code — опционально)."
            " Можно прислать .txt файл."
        )
        await query.answer()
    else:
        await state.set_state(AddExistingStates.waiting_for_input)
        await query.message.answer(
            "Ожидаю данные для добавления существующих аккаунтов.\nФормат: email:password. "
            "Можно прислать .txt файл."
        )
        await query.answer()

async def _get_lines_from_message_or_file(message: Message):
    lines = []
    if message.text and not message.document:
        for l in message.text.splitlines():
            l = l.strip()
            if l:
                lines.append(l)
    elif message.document:
        fpath = await message.document.download()
        text = fpath.read_text(encoding='utf-8', errors='ignore')
        for l in text.splitlines():
            l = l.strip()
            if l:
                lines.append(l)
    else:
        raise ValueError("Ожидается текст или .txt файл.")
    if not lines:
        raise ValueError("Не найдено ни одной строки с данными.")
    return lines

@router.message()
async def receive_accounts(message: Message, state: FSMContext):
    current = await state.get_state()
    if current is None:
        return
    try:
        lines = await _get_lines_from_message_or_file(message)
    except ValueError as e:
        await message.answer(f"Ошибка: {e}")
        await state.clear()
        return

    await message.answer(
        f"Начинаю обработку {len(lines)} записей. Вы будете получать статус по каждой записи."
    )
    await process_accounts_lines(user_message=message, lines=lines, state=state)
    await state.clear()
