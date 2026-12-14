# Схема БД (SQL-запросы для создания таблиц)

CREATE_USERS = """
CREATE TABLE IF NOT EXISTS Users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_GARAGE = """
CREATE TABLE IF NOT EXISTS Garage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    vin TEXT,
    make TEXT,
    model TEXT,
    year INTEGER,
    engine TEXT,
    saved_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(user_id)
);
"""

CREATE_PARTS_CACHE = """
CREATE TABLE IF NOT EXISTS Parts_Cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    oem TEXT,
    analog_brand TEXT,
    price REAL,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_SEARCH_HISTORY = """
CREATE TABLE IF NOT EXISTS Search_History (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    query TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""