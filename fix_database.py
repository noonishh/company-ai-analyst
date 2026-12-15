
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "company.db"

connection = sqlite3.connect(DB_PATH)

try:
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM sales
    """)

    before = cursor.fetchone()[0]

    if before != 12:
        raise Exception(
            f"Ожидалось 12 записей продаж, найдено {before}. "
            "Удаление отменено."
        )

    cursor.execute("""
        DELETE FROM sales
        WHERE id IN (
            SELECT id
            FROM (
                SELECT
                    id,
                    ROW_NUMBER() OVER (
                        PARTITION BY
                            customer_id,
                            sale_date,
                            product,
                            quantity,
                            amount
                        ORDER BY id
                    ) AS duplicate_number
                FROM sales
            )
            WHERE duplicate_number > 1
        )
    """)

    deleted = cursor.rowcount

    if deleted != 6:
        raise Exception(
            f"Ожидалось удалить 6 дублей, удалено {deleted}. "
            "Изменения отменены."
        )

    connection.commit()

    print("Дубли успешно удалены!")
    print("Удалено записей:", deleted)

    cursor.execute("""
        SELECT product, SUM(quantity), SUM(amount)
        FROM sales
        GROUP BY product
        ORDER BY product
    """)

    print("\nПРОДАЖИ ПО ТОВАРАМ:")

    for row in cursor.fetchall():
        print(row)

    cursor.execute("SELECT SUM(amount) FROM sales")
    print("\nОБЩАЯ ВЫРУЧКА:", cursor.fetchone()[0], "руб.")

except Exception as error:
    connection.rollback()
    print("Ошибка. Изменения отменены:", error)

finally:
    connection.close()
