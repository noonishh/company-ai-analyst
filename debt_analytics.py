
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "company.db"


def analyze_debts():
    """Показывает задолженности клиентов."""

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT customers.name, debts.debt_amount
        FROM debts
        JOIN customers ON debts.customer_id = customers.id
        ORDER BY debts.debt_amount DESC
    """)

    results = cursor.fetchall()
    connection.close()

    print("АНАЛИЗ ЗАДОЛЖЕННОСТЕЙ")
    print("---------------------")

    total_debt = 0

    for name, amount in results:
        total_debt += amount
        print(f"{name}: {amount:,.0f} руб.")

    print("---------------------")
    print(f"ОБЩАЯ ЗАДОЛЖЕННОСТЬ: {total_debt:,.0f} руб.")

    if results:
        print(f"КРУПНЕЙШИЙ ДОЛЖНИК: {results[0][0]}")


if __name__ == "__main__":
    analyze_debts()
