CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT UNIQUE,
    age INTEGER,
    gender TEXT,
    income TEXT,
    occupation TEXT,
    city TEXT,
    caste TEXT
);

CREATE TABLE IF NOT EXISTS schemes (
    scheme_id INTEGER PRIMARY KEY,
    scheme_name TEXT,
    scheme_name_tamil TEXT,
    description_en TEXT,
    description_ta TEXT
);

CREATE TABLE IF NOT EXISTS recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_email TEXT,
    scheme_id INTEGER,
    score REAL
);