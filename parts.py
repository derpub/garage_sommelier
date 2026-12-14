from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from db.database import get_cars
from db.database import get_cars, add_search_history
from services.api_mock import get_parts

router = Router()

CATEGORIES = {
    "oil_filter": "Масляный фильтр",
    "air_filter": "Воздушный фильтр",
    "brake_pads": "Тормозные колодки",
    "spark_plugs": "Свечи зажигания",
    "suspension": "Подвеска",
}


def categories_keyboard() -> InlineKeyboardMarkup:
    kb = []
    for key, title in CATEGORIES.items():
        kb.append([InlineKeyboardButton(text=title, callback_data=f"part_cat:{key}")])
    kb.append([InlineKeyboardButton(text="⬅️ В гараж", callback_data="garage_back")])
    return InlineKeyboardMarkup(inline_keyboard=kb)


@router.callback_query(F.data.startswith("select_car:"))
async def on_select_car(callback: CallbackQuery):
    car_id = int(callback.data.split(":")[1])
    cars = await get_cars(callback.from_user.id)
    car = next((c for c in cars if c[0] == car_id), None)
    if not car:
        await callback.answer("Авто не найдено", show_alert=True)
        return

    _, vin, make, model, year, engine = car
    await callback.message.edit_text(
        f"Авто: {make} {model} ({year}), {engine}\nВыберите, что ищем:",
        reply_markup=categories_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("part_cat:"))
async def on_select_category(callback: CallbackQuery):
    category_key = callback.data.split(":")[1]
    category_name = CATEGORIES.get(category_key, "Запчасть")

    parts = await get_parts(make="Toyota", model="Camry", year=2018, query=category_name)

    if not parts:
        await callback.message.edit_text(
            "Ничего не найдено. Попробуйте другую категорию.",
            reply_markup=categories_keyboard(),
        )
        await callback.answer()
        return

    # Формируем ответ
    lines = [f"🔎 <b>{category_name}</b>\n"]
    for part in parts:
        lines.append(f"<b>OEM:</b> <code>{part['oem']}</code>")
        lines.append("<b>Аналоги:</b>")
        for analog in part["analogs"]:
            lines.append(
                f"• {analog['brand']} — {analog['part_number']} — {analog['price']} ₽"
            )
        lines.append("")

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад к категориям", callback_data="garage_back")]
        ]
    )

    await callback.message.edit_text("\n".join(lines), reply_markup=kb, parse_mode="HTML")
    await callback.answer()
    await add_search_history(callback.from_user.id, category_name)


@router.callback_query(F.data == "garage_back")
async def on_garage_back(callback: CallbackQuery):
    from handlers.garage import send_garage_list
    await send_garage_list(callback.message, callback.from_user.id)
    await callback.answer()