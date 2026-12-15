
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "company.db"


def analyze_products():
    """Анализирует продажи и выручку по товарам."""

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            product,
            SUM(quantity) AS total_quantity,
            SUM(amount) AS total_revenue
        FROM sales
        GROUP BY product
        ORDER BY total_revenue DESC
    """)

    results = cursor.fetchall()
    connection.close()

    return results
