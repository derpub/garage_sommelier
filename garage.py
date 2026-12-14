from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from db.database import add_car, get_cars, delete_car
from services.vin_validator import is_valid_vin
from services.api_mock import decode_vin

router = Router()


class AddCar(StatesGroup):
    waiting_vin = State()


@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext):
    await state.set_state(AddCar.waiting_vin)
    await message.answer("Введите 17-значный VIN-код автомобиля:")


@router.message(AddCar.waiting_vin, F.text.startswith("/"))
async def cancel_vin_by_command(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Ввод VIN отменён. Используйте /search или /garage.")


@router.message(AddCar.waiting_vin, F.text)
async def process_vin(message: Message, state: FSMContext):
    vin = (message.text or "").strip().upper()
    if not is_valid_vin(vin):
        await message.answer("❌ Некорректный VIN. Нужно 17 символов (латиница без I/O/Q + цифры). Попробуйте ещё раз:")
        return

    car = await decode_vin(vin)
    await add_car(
        user_id=message.from_user.id,
        vin=car["vin"],
        make=car["make"],
        model=car["model"],
        year=car["year"],
        engine=car["engine"],
    )
    await state.clear()
    await message.answer(
        f"✅ Автомобиль сохранён в «Гараж»:\n"
        f"{car['make']} {car['model']} ({car['year']}), {car['engine']}\n"
        f"VIN: {car['vin']}\n\n"
        "Посмотреть гараж: /garage"
    )


async def send_garage_list(message: Message, user_id: int):
    cars = await get_cars(user_id)
    if not cars:
        await message.answer("Гараж пуст. Добавьте авто: /add или /search")
        return

    lines = ["🚗 Ваш гараж:"]
    kb = []
    for car_id, vin, make, model, year, engine in cars:
        lines.append(f"#{car_id}: {make} {model} ({year}), {engine} — VIN: {vin or '—'}")
        kb.append([
            InlineKeyboardButton(
                text=f"🔍 Подобрать запчасть: {make} {model}",
                callback_data=f"select_car:{car_id}"
            ),
            InlineKeyboardButton(
                text="🗑 Удалить",
                callback_data=f"del_car:{car_id}"
            ),
        ])

    kb.append([InlineKeyboardButton(text="➕ Добавить авто", callback_data="noop_add")])

    await message.answer(
        "\n".join(lines),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=kb)
    )


@router.message(Command("garage"))
async def cmd_garage(message: Message):
    await send_garage_list(message, message.from_user.id)


@router.callback_query(F.data == "noop_add")
async def on_noop_add(callback: CallbackQuery):
    await callback.answer("Используйте команду /add или /search", show_alert=True)


@router.callback_query(F.data.startswith("del_car:"))
async def on_delete_car(callback: CallbackQuery):
    car_id = int(callback.data.split(":")[1])
    await delete_car(car_id, callback.from_user.id)
    await callback.answer("Авто удалено 🗑", show_alert=True)
    await send_garage_list(callback.message, callback.from_user.id)