
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "company.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

print("ВСЕ ЗАПИСИ ПРОДАЖ:")
cursor.execute("""
    SELECT id, customer_id, sale_date, product, quantity, amount
    FROM sales
    ORDER BY product, sale_date, id
""")

for row in cursor.fetchall():
    print(row)

print("\nВСЕ ЗАПИСИ ЗАДОЛЖЕННОСТЕЙ:")
cursor.execute("""
    SELECT id, customer_id, debt_amount
    FROM debts
    ORDER BY customer_id, id
""")

for row in cursor.fetchall():
    print(row)

connection.close()
