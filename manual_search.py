from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from db.database import add_car
from db.database import add_car, add_search_history
from services.api_mock import get_parts

router = Router()


class ManualSearch(StatesGroup):
    choosing_make = State()
    choosing_model = State()
    choosing_year = State()
    choosing_engine = State()
    choosing_part = State()


# Заглушки справочников (потом можно заменить на API)
CAR_DATA = {
    "Toyota": {
        "Camry": {
            "years": [2018, 2019, 2020],
            "engines": ["2.0L", "2.5L", "3.5L"],
        },
        "Corolla": {
            "years": [2019, 2020, 2021],
            "engines": ["1.6L", "1.8L"],
        },
    },
    "BMW": {
        "3 Series": {
            "years": [2019, 2020, 2021],
            "engines": ["2.0L Turbo", "3.0L Turbo"],
        },
        "X5": {
            "years": [2018, 2019, 2020],
            "engines": ["3.0L", "4.4L"],
        },
    },
    "Lada": {
        "Vesta": {
            "years": [2020, 2021, 2022],
            "engines": ["1.6L", "1.8L"],
        },
        "Granta": {
            "years": [2020, 2021, 2022],
            "engines": ["1.6L", "1.8L"],
        },
    },
}


def make_keyboard():
    kb = [[InlineKeyboardButton(text=m, callback_data=f"m_make:{m}")] for m in CAR_DATA]
    kb.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="manual_back")])
    return InlineKeyboardMarkup(inline_keyboard=kb)


def model_keyboard(make: str):
    models = CAR_DATA[make]
    kb = [[InlineKeyboardButton(text=mo, callback_data=f"m_model:{make}:{mo}")] for mo in models]
    kb.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="manual_makes")])
    return InlineKeyboardMarkup(inline_keyboard=kb)


def year_keyboard(make: str, model: str):
    years = CAR_DATA[make][model]["years"]
    kb = [[InlineKeyboardButton(text=str(y), callback_data=f"m_year:{make}:{model}:{y}")] for y in years]
    kb.append([InlineKeyboardButton(text="⬅️ Назад", callback_data=f"m_back_models:{make}")])
    return InlineKeyboardMarkup(inline_keyboard=kb)


def engine_keyboard(make: str, model: str, year: int):
    engines = CAR_DATA[make][model]["engines"]
    kb = [[InlineKeyboardButton(text=e, callback_data=f"m_engine:{make}:{model}:{year}:{e}")] for e in engines]
    kb.append([InlineKeyboardButton(text="⬅️ Назад", callback_data=f"m_back_years:{make}:{model}")])
    return InlineKeyboardMarkup(inline_keyboard=kb)


def parts_keyboard():
    categories = {
        "oil_filter": "Масляный фильтр",
        "air_filter": "Воздушный фильтр",
        "brake_pads": "Тормозные колодки",
        "spark_plugs": "Свечи зажигания",
        "suspension": "Подвеска",
    }
    kb = [[InlineKeyboardButton(text=t, callback_data=f"m_part:{k}")] for k, t in categories.items()]
    return InlineKeyboardMarkup(inline_keyboard=kb)


@router.message(Command("search"))
async def cmd_search(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(ManualSearch.choosing_make)
    await message.answer("Выберите марку автомобиля:", reply_markup=make_keyboard())


@router.callback_query(F.data == "manual_makes")
async def back_to_makes(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ManualSearch.choosing_make)
    await callback.message.edit_text("Выберите марку автомобиля:", reply_markup=make_keyboard())
    await callback.answer()


@router.callback_query(F.data.startswith("m_make:"))
async def choose_make(callback: CallbackQuery, state: FSMContext):
    make = callback.data.split(":")[1]
    await state.update_data(make=make)
    await state.set_state(ManualSearch.choosing_model)
    await callback.message.edit_text(f"Марка: {make}\nВыберите модель:", reply_markup=model_keyboard(make))
    await callback.answer()


@router.callback_query(F.data.startswith("m_back_models:"))
async def back_to_models(callback: CallbackQuery, state: FSMContext):
    make = callback.data.split(":")[1]
    await state.set_state(ManualSearch.choosing_model)
    await callback.message.edit_text(f"Марка: {make}\nВыберите модель:", reply_markup=model_keyboard(make))
    await callback.answer()


@router.callback_query(F.data.startswith("m_model:"))
async def choose_model(callback: CallbackQuery, state: FSMContext):
    _, make, model = callback.data.split(":")
    await state.update_data(model=model)
    await state.set_state(ManualSearch.choosing_year)
    await callback.message.edit_text(
        f"{make} {model}\nВыберите год выпуска:",
        reply_markup=year_keyboard(make, model),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("m_back_years:"))
async def back_to_years(callback: CallbackQuery, state: FSMContext):
    _, make, model = callback.data.split(":")
    await state.set_state(ManualSearch.choosing_year)
    await callback.message.edit_text(
        f"{make} {model}\nВыберите год выпуска:",
        reply_markup=year_keyboard(make, model),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("m_year:"))
async def choose_year(callback: CallbackQuery, state: FSMContext):
    _, make, model, year = callback.data.split(":")
    await state.update_data(year=int(year))
    await state.set_state(ManualSearch.choosing_engine)
    await callback.message.edit_text(
        f"{make} {model} ({year})\nВыберите двигатель:",
        reply_markup=engine_keyboard(make, model, int(year)),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("m_engine:"))
async def choose_engine(callback: CallbackQuery, state: FSMContext):
    _, make, model, year, engine = callback.data.split(":")
    year = int(year)
    await state.update_data(engine=engine)
    await state.set_state(ManualSearch.choosing_part)

    # Сохраняем авто в "Гараж" (без VIN)
    await add_car(
        user_id=callback.from_user.id,
        vin=None,
        make=make,
        model=model,
        year=year,
        engine=engine,
    )

    await callback.message.edit_text(
        f"✅ Авто добавлено в гараж: {make} {model} ({year}), {engine}\n\n"
        "Выберите запчасть:",
        reply_markup=parts_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("m_part:"))
async def choose_part(callback: CallbackQuery, state: FSMContext):
    part_key = callback.data.split(":")[1]
    part_names = {
        "oil_filter": "Масляный фильтр",
        "air_filter": "Воздушный фильтр",
        "brake_pads": "Тормозные колодки",
        "spark_plugs": "Свечи зажигания",
        "suspension": "Подвеска",
    }
    part_name = part_names.get(part_key, "Запчасть")

    data = await state.get_data()
    make = data.get("make", "Toyota")
    model = data.get("model", "Camry")
    year = data.get("year", 2018)

    parts = await get_parts(make=make, model=model, year=year, query=part_name)

    lines = [f"🔎 <b>{part_name}</b> для {make} {model} ({year})\n"]
    for part in parts:
        lines.append(f"<b>OEM:</b> <code>{part['oem']}</code>")
        lines.append("<b>Аналоги:</b>")
        for analog in part["analogs"]:
            lines.append(
                f"• {analog['brand']} — {analog['part_number']} — {analog['price']} ₽"
            )
        lines.append("")

    await callback.message.edit_text(
        "\n".join(lines),
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="manual_makes")]
        ])
    )
    await callback.answer()
    await add_search_history(callback.from_user.id, f"{make} {model} {year} — {part_name}")


@router.callback_query(F.data == "manual_back")
async def manual_back(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "Ручной поиск отменён. Используйте /garage для просмотра сохранённых авто.",
    )
    await callback.answer()