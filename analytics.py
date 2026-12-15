
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "company.db"


def get_revenue_by_month(month):
    """Считает выручку за указанный месяц."""

    # Поддерживаем форматы 10, 11, 2026-10 и 2026-11
    month = str(month)[-2:]

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM sales
        WHERE strftime('%m', sale_date) = ?
    """, (month,))

    result = cursor.fetchone()[0]
    connection.close()

    return result


if __name__ == "__main__":
    october_revenue = get_revenue_by_month("10")
    november_revenue = get_revenue_by_month("11")

    difference = november_revenue - october_revenue

    print("АНАЛИЗ ВЫРУЧКИ КОМПАНИИ")
    print("-----------------------")
    print(f"Выручка за октябрь: {october_revenue:,.0f} руб.")
    print(f"Выручка за ноябрь: {november_revenue:,.0f} руб.")
    print(f"Разница: {difference:,.0f} руб.")

    if october_revenue > 0:
        growth = difference / october_revenue * 100
        print(f"Изменение выручки: {growth:.1f}%")
