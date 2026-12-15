
from fastmcp import FastMCP
from contextlib import redirect_stdout
from io import StringIO

from analytics import get_revenue_by_month
from customer_analytics import compare_customers
from debt_analytics import analyze_debts
from product_analytics import analyze_products

mcp = FastMCP("Company AI Analyst")


def get_report(function):
    """Получает текстовый отчёт от аналитической функции."""
    output = StringIO()

    with redirect_stdout(output):
        function()

    return output.getvalue()


@mcp.tool()
def get_revenue(month: str) -> str:
    """Показывает выручку компании за месяц.
    10 — октябрь, 11 — ноябрь.
    """
    if month not in ("10", "11"):
        return "Пока доступны только октябрь и ноябрь."

    revenue = get_revenue_by_month(month)
    return f"Выручка за месяц: {revenue:,.0f} руб."


@mcp.tool()
def get_customer_comparison() -> str:
    """Сравнивает покупки клиентов за октябрь и ноябрь."""
    return get_report(compare_customers)


@mcp.tool()
def get_debts() -> str:
    """Показывает задолженности клиентов."""
    return get_report(analyze_debts)


@mcp.tool()
def get_products() -> str:
    """Показывает продажи, количество и выручку по каждому товару."""
    results = analyze_products()

    if not results:
        return "Пока нет данных о продажах товаров."

    report = ["АНАЛИЗ ПРОДАЖ ТОВАРОВ", "---------------------"]

    total_revenue = 0

    for product, quantity, revenue in results:
        total_revenue += revenue
        report.append(
            f"{product}: продано {quantity:g} единиц, "
            f"выручка {revenue:,.0f} руб."
        )

    report.append("---------------------")
    report.append(f"ОБЩАЯ ВЫРУЧКА: {total_revenue:,.0f} руб.")

    return "\n".join(report)


if __name__ == "__main__":
    mcp.run()
