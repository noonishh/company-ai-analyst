
import sqlite3
from pathlib import Path
from math import isclose

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "company.db"


def check_business_data():
    """Проверяет выручку, продажи клиентов и задолженности."""

    errors = []
    results = {}

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    try:
        # 1. Выручка по месяцам
        cursor.execute("""
            SELECT
                SUM(CASE WHEN strftime('%m', sale_date) = '10'
                    THEN amount ELSE 0 END),
                SUM(CASE WHEN strftime('%m', sale_date) = '11'
                    THEN amount ELSE 0 END)
            FROM sales
        """)

        october, november = cursor.fetchone()
        october = october or 0
        november = november or 0

        total_monthly = october + november

        results["Выручка за октябрь"] = october
        results["Выручка за ноябрь"] = november
        results["Общая выручка"] = total_monthly

        # 2. Выручка по товарам
        cursor.execute("""
            SELECT SUM(amount)
            FROM sales
        """)

        total_products = cursor.fetchone()[0] or 0
        results["Выручка по товарам"] = total_products

        if not isclose(total_monthly, total_products):
            errors.append(
                "Выручка по месяцам не совпадает с продажами товаров."
            )

        # 3. Продажи по каждому клиенту
        cursor.execute("""
            SELECT
                customers.name,
                SUM(CASE
                    WHEN strftime('%m', sales.sale_date) = '10'
                    THEN sales.amount ELSE 0
                END),
                SUM(CASE
                    WHEN strftime('%m', sales.sale_date) = '11'
                    THEN sales.amount ELSE 0
                END)
            FROM customers
            LEFT JOIN sales ON customers.id = sales.customer_id
            GROUP BY customers.id, customers.name
            ORDER BY customers.name
        """)

        customers = cursor.fetchall()

        customer_october = sum(row[1] or 0 for row in customers)
        customer_november = sum(row[2] or 0 for row in customers)
        customer_total = customer_october + customer_november

        results["Продажи по клиентам"] = customer_total

        if not isclose(customer_october, october):
            errors.append(
                "Продажи клиентов за октябрь не совпадают с выручкой."
            )

        if not isclose(customer_november, november):
            errors.append(
                "Продажи клиентов за ноябрь не совпадают с выручкой."
            )

        # 4. Проверка процентов изменения покупок
        print("\nПРОВЕРКА ИЗМЕНЕНИЯ ПОКУПОК КЛИЕНТОВ")
        print("----------------------------------")

        for name, old, new in customers:
            old = old or 0
            new = new or 0

            if old > 0:
                percent = (new - old) / old * 100
            else:
                percent = 0

            print(f"{name}: {percent:+.2f}%")

        # 5. Задолженности
        cursor.execute("""
            SELECT customers.name, debts.debt_amount
            FROM debts
            JOIN customers ON debts.customer_id = customers.id
            ORDER BY debts.debt_amount DESC
        """)

        debts = cursor.fetchall()

        total_debt = sum(row[1] for row in debts)
        results["Общая задолженность"] = total_debt

        if debts:
            largest_debtor = debts[0][0]
        else:
            largest_debtor = "Нет задолженностей"

        results["Крупнейший должник"] = largest_debtor

        # Контрольные значения для нашей учебной базы.
        # При изменении учебных данных их нужно будет обновить.
        if not isclose(total_debt, 50000):
            errors.append(
                "Общая задолженность отличается от контрольных 50 000 руб."
            )

        if debts and largest_debtor != "ООО Василёк":
            errors.append(
                "Крупнейший должник отличается от контрольного результата."
            )

    finally:
        connection.close()

    return {
        "success": len(errors) == 0,
        "errors": errors,
        "results": results
    }


if __name__ == "__main__":
    report = check_business_data()

    print("\nРЕЗУЛЬТАТ ПРОВЕРКИ")
    print("------------------")

    for name, value in report["results"].items():
        if isinstance(value, (int, float)):
            print(f"{name}: {value:,.0f} руб.")
        else:
            print(f"{name}: {value}")

    if report["success"]:
        print("\nВСЕ ПРОВЕРКИ ПРОЙДЕНЫ!")
    else:
        print("\nНАЙДЕНЫ РАСХОЖДЕНИЯ:")

        for error in report["errors"]:
            print("-", error)
