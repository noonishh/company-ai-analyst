
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "company.db"


def compare_customers():
    """Сравнивает покупки каждого клиента за октябрь и ноябрь."""

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            customers.name,
            SUM(CASE
                WHEN strftime('%m', sales.sale_date) = '10'
                THEN sales.amount ELSE 0
            END) AS october,
            SUM(CASE
                WHEN strftime('%m', sales.sale_date) = '11'
                THEN sales.amount ELSE 0
            END) AS november
        FROM customers
        LEFT JOIN sales ON customers.id = sales.customer_id
        GROUP BY customers.id, customers.name
        ORDER BY customers.name
    """)

    results = cursor.fetchall()
    connection.close()

    print("АНАЛИЗ ПОКУПОК КЛИЕНТОВ")
    print("-----------------------")

    for name, october, november in results:
        difference = november - october

        if october > 0:
            percent = difference / october * 100
        else:
            percent = 0

        if difference > 0:
            status = "ПОКУПОК БОЛЬШЕ"
        elif difference < 0:
            status = "ПОКУПОК МЕНЬШЕ"
        else:
            status = "БЕЗ ИЗМЕНЕНИЙ"

        print(f"\nКлиент: {name}")
        print(f"Октябрь: {october:,.0f} руб.")
        print(f"Ноябрь: {november:,.0f} руб.")
        print(f"Изменение: {percent:+.1f}%")
        print(f"Результат: {status}")


if __name__ == "__main__":
    compare_customers()
