
import sqlite3
from pathlib import Path

# Создаём путь к нашей учебной базе данных
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "company.db"

# Подключаемся к базе данных
connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# Создаём таблицу клиентов
cursor.execute("""
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
)
""")

# Создаём таблицу продаж
cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    sale_date TEXT,
    product TEXT,
    quantity REAL,
    amount REAL,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
)
""")

# Добавляем учебных клиентов
cursor.executemany("""
INSERT OR IGNORE INTO customers (id, name)
VALUES (?, ?)
""", [
    (1, "ООО Ромашка"),
    (2, "ООО Василёк"),
    (3, "ООО Лютик")
])

# Добавляем вымышленные продажи за октябрь и ноябрь 2026 года
cursor.executemany("""
INSERT INTO sales (customer_id, sale_date, product, quantity, amount)
VALUES (?, ?, ?, ?, ?)
""", [
    (1, "2026-10-05", "Товар А", 100, 50000),
    (1, "2026-11-05", "Товар А", 130, 65000),
    (2, "2026-10-10", "Товар Б", 80, 40000),
    (2, "2026-11-10", "Товар Б", 60, 30000),
    (3, "2026-10-15", "Товар В", 50, 25000),
    (3, "2026-11-15", "Товар В", 75, 37500)
])

# Создаём таблицу задолженностей
cursor.execute("""
CREATE TABLE IF NOT EXISTS debts (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    debt_amount REAL,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
)
""")

# Добавляем учебные задолженности клиентов
cursor.executemany("""
INSERT INTO debts (customer_id, debt_amount)
VALUES (?, ?)
""", [
    (1, 15000),
    (2, 30000),
    (3, 5000)
])

connection.commit()
connection.close()

print("Учебная база данных успешно создана!")
print(f"Файл базы данных: {DB_PATH}")
