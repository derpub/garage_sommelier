import aiosqlite
from config import DB_PATH
from db.models import (
    CREATE_USERS,
    CREATE_GARAGE,
    CREATE_PARTS_CACHE,
    CREATE_SEARCH_HISTORY,
)


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(CREATE_USERS)
        await db.execute(CREATE_GARAGE)
        await db.execute(CREATE_PARTS_CACHE)
        await db.execute(CREATE_SEARCH_HISTORY)
        await db.commit()


async def ensure_user(user_id: int, username: str | None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO Users (user_id, username) VALUES (?, ?)",
            (user_id, username),
        )
        await db.commit()


async def add_car(user_id: int, vin=None, make=None, model=None, year=None, engine=None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO Garage (user_id, vin, make, model, year, engine)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, vin, make, model, year, engine),
        )
        await db.commit()


async def get_cars(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id, vin, make, model, year, engine FROM Garage WHERE user_id = ?",
            (user_id,),
        )
        return await cursor.fetchall()


async def delete_car(car_id: int, user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "DELETE FROM Garage WHERE id = ? AND user_id = ?",
            (car_id, user_id),
        )
        await db.commit()

async def add_search_history(user_id: int, query: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO Search_History (user_id, query) VALUES (?, ?)",
            (user_id, query),
        )
        await db.commit()


async def get_search_history(user_id: int, limit: int = 10):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT query, created_at FROM Search_History WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        )
        return await cursor.fetchall()