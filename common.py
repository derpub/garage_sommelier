from aiogram import Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

from db.database import ensure_user, get_search_history
from handlers.garage import send_garage_list

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await ensure_user(message.from_user.id, message.from_user.username)
    await message.answer(
        "Привет! Я «Гаражный Сомелье» 🚗\n\n"
        "Помогу подобрать запчасть по VIN или вручную.\n\n"
        "Команды:\n"
        "/add — добавить автомобиль по VIN\n"
        "/search — ручной поиск авто\n"
        "/garage — мой гараж\n"
        "/history — история поиска\n"
        "/help — справка"
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "Справка:\n"
        "/add — добавить авто по VIN\n"
        "/search — ручной поиск авто\n"
        "/garage — список сохранённых авто\n"
        "/history — последние запросы\n"
        "/help — это сообщение"
    )


@router.message(Command("garage"))
async def cmd_garage(message: Message):
    await send_garage_list(message, message.from_user.id)


@router.message(Command("history"))
async def cmd_history(message: Message):
    history = await get_search_history(message.from_user.id)
    if not history:
        await message.answer("История поиска пуста.")
        return

    lines = ["🕘 Ваши последние запросы:"]
    for query, created_at in history:
        lines.append(f"• {query} ({created_at})")
    await message.answer("\n".join(lines))