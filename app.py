
import streamlit as st
st.markdown("""
<style>

/* Розовые овальные кнопки */
.stButton button {
    border-radius: 50px !important;
    background-color: #F8BBD0 !important;
    color: #49313B !important;
    border: 1px solid #F48FB1 !important;
    padding: 12px 28px !important;
    font-weight: bold !important;
}

/* Кнопки при наведении */
/* Объёмные розовые кнопки */
.stButton > button {
    border-radius: 50px !important;
    background: linear-gradient(145deg, #FCE4EC, #F8BBD0) !important;
    color: #795064 !important;
    border: 1px solid #F4B6CC !important;
    padding: 10px 22px !important;
    font-weight: 700 !important;
    min-height: 48px !important;
    box-shadow: 0 5px 12px rgba(190, 120, 150, 0.20) !important;
    transition: all 0.25s ease !important;
}
/* Возвращаем нежно-голубой цвет */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #E1F5FE, #B3E5FC) !important;
    border: 1px solid #B3E5FC !important;
    border-radius: 24px !important;
    padding: 20px !important;
    box-shadow: 0 6px 16px rgba(100, 170, 200, 0.18) !important;
}

[data-testid="stMetricValue"] {
    color: #263746 !important;
    font-weight: 800 !important;
}

[data-testid="stMetricLabel"] {
    color: #455A64 !important;
}
/* Эффект при наведении */
.stButton > button:hover {
    background: linear-gradient(145deg, #F8BBD0, #F48FB1) !important;
    color: #663B50 !important;
    transform: translateY(-3px) !important;
    box-shadow: 0 8px 18px rgba(190, 120, 150, 0.30) !important;
}

/* Заголовки */
h1, h2, h3 {
    color: #AD6683 !important;
}

/* Разделители */
hr {
    border-color: #F8BBD0 !important;
}

</style>
""", unsafe_allow_html=True)
import pandas as pd

from analytics import get_revenue_by_month
from customer_analytics import compare_customers
from debt_analytics import analyze_debts
from product_analytics import analyze_products
from ai_assistant import ask_gemini
from quality_check import check_business_data

from contextlib import redirect_stdout
from io import StringIO


st.set_page_config(
    page_title="Company AI Analyst",
    page_icon="📊",
    layout="wide"
)


# СОСТОЯНИЕ ПРИЛОЖЕНИЯ

reports = ["revenue", "customers", "debts", "products"]

for report in reports:
    if report not in st.session_state:
        st.session_state[report] = False

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "full_analysis" not in st.session_state:
    st.session_state.full_analysis = None

if "quality_report" not in st.session_state:
    st.session_state.quality_report = None


# ЗАГОЛОВОК

st.title("📊 Company AI Analyst")
st.subheader("Панель управления бизнес-аналитикой")

st.write(
    "Добро пожаловать! Здесь находится наш "
    "интеллектуальный помощник для анализа бизнеса."
)

st.divider()


# ОСНОВНЫЕ ПОКАЗАТЕЛИ

st.header("Основные показатели компании")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Выручка", "247 500 ₽")

with col2:
    st.metric("Задолженность", "50 000 ₽")

with col3:
    st.metric("Клиенты", "3")

st.divider()


# АНАЛИТИЧЕСКИЕ ИНСТРУМЕНТЫ

st.header("Аналитические инструменты")

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):
        st.markdown("### 📊 Финансы")
        if st.button("📈 Анализ выручки", use_container_width=True):
            st.session_state.revenue = not st.session_state.revenue

        if st.button("💰 Анализ задолженностей", use_container_width=True):
            st.session_state.debts = not st.session_state.debts

with col2:
    with st.container(border=True):
        st.markdown("### 👥 Продажи")
        if st.button("👥 Анализ клиентов", use_container_width=True):
            st.session_state.customers = not st.session_state.customers

        if st.button("📦 Анализ товаров", use_container_width=True):
            st.session_state.products = not st.session_state.products

st.divider()


# АНАЛИЗ ВЫРУЧКИ

if st.session_state.revenue:
    st.subheader("📈 Отчёт по выручке")

    october = get_revenue_by_month("10")
    november = get_revenue_by_month("11")

    difference = november - october

    report_col1, report_col2 = st.columns(2)

    report_col1.metric("Октябрь", f"{october:,.0f} ₽")
    report_col2.metric(
        "Ноябрь",
        f"{november:,.0f} ₽",
        f"{difference:+,.0f} ₽"
    )

    if october > 0:
        growth = difference / october * 100
        st.write(f"Изменение выручки: {growth:+.1f}%")

    chart_data = pd.DataFrame({
        "Месяц": ["Октябрь", "Ноябрь"],
        "Выручка": [october, november]
    })

    st.bar_chart(chart_data, x="Месяц", y="Выручка")

    st.divider()


# АНАЛИЗ КЛИЕНТОВ

if st.session_state.customers:
    st.subheader("👥 Отчёт по клиентам")

    output = StringIO()

    with redirect_stdout(output):
        compare_customers()

    st.text(output.getvalue())

    st.divider()


# АНАЛИЗ ЗАДОЛЖЕННОСТЕЙ

if st.session_state.debts:
    st.subheader("💰 Отчёт по задолженностям")

    output = StringIO()

    with redirect_stdout(output):
        analyze_debts()

    st.text(output.getvalue())

    st.divider()


# АНАЛИЗ ТОВАРОВ

if st.session_state.products:
    st.subheader("📦 Отчёт по товарам")

    results = analyze_products()

    if results:
        df = pd.DataFrame(
            results,
            columns=[
                "Товар",
                "Продано единиц",
                "Выручка, руб."
            ]
        )

        st.dataframe(df, use_container_width=True)

        st.subheader("Выручка по товарам")

        st.bar_chart(
            df,
            x="Товар",
            y="Выручка, руб."
        )

        best_product = df.iloc[0]

        st.success(
            f"Лидер по выручке: {best_product['Товар']} "
            f"— {best_product['Выручка, руб.']:,.0f} ₽"
        )
    else:
        st.info("Пока нет данных о продажах товаров.")

    st.divider()


# ПОЛНЫЙ АНАЛИЗ БИЗНЕСА

st.header("📊 Полный анализ бизнеса")

st.write(
    "Сначала Python проверит данные, "
    "затем Gemini сформирует аналитический отчёт."
)

if st.button(
    "🚀 Сформировать полный анализ",
    use_container_width=True
):

    try:
        with st.spinner("Python проверяет данные компании..."):

            quality_report = check_business_data()

            st.session_state.quality_report = quality_report

            if not quality_report["success"]:
                st.session_state.full_analysis = None

                st.error(
                    "Обнаружены расхождения в данных. "
                    "Полный анализ остановлен."
                )

                for error in quality_report["errors"]:
                    st.write("❌", error)

            else:
                with st.spinner("Python проверил данные. Gemini готовит отчёт..."):

                    analysis = ask_gemini(
                        "Проведи полный анализ бизнеса по всем четырём направлениям. "
                        "Обязательно используй все четыре MCP-инструмента. "
                        "Покажи фактические показатели, найди сильные и слабые стороны "
                        "и предложи практические рекомендации. "
                        "Не путай выручку с поступлением денежных средств. "
                        "Отделяй факты от предположений.",
                        []
                    )

                    st.session_state.full_analysis = analysis

    except Exception as e:
        st.error("Не удалось выполнить полный анализ.")
        st.exception(e)


# РЕЗУЛЬТАТ ПРОВЕРКИ PYTHON

if st.session_state.quality_report:

    st.subheader("🛡 Контроль качества данных")

    quality = st.session_state.quality_report

    if quality["success"]:
        st.success("Python проверил данные. Расхождений не обнаружено.")

    else:
        st.error("Python обнаружил ошибки в данных.")

    for name, value in quality["results"].items():

        if isinstance(value, (int, float)):
            st.write(f"**{name}:** {value:,.0f} ₽")
        else:
            st.write(f"**{name}:** {value}")

    for error in quality["errors"]:
        st.warning(error)


# РЕЗУЛЬТАТ ПОЛНОГО АНАЛИЗА

if st.session_state.full_analysis:
    st.subheader("Результаты полного анализа")
    st.markdown(st.session_state.full_analysis)

st.divider()


# AI-АНАЛИТИК

st.header("🤖 AI-аналитик")

st.write(
    "Задавай вопросы о выручке, клиентах, товарах "
    "и задолженностях компании."
)


# ИСТОРИЯ ДИАЛОГА

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# НОВЫЙ ВОПРОС

question = st.chat_input("Напиши вопрос AI-аналитику...")

if question:

    st.session_state.chat_history.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    previous_history = st.session_state.chat_history[:-1]

    with st.chat_message("assistant"):

        with st.spinner("Анализирую данные компании..."):

            try:
                answer = ask_gemini(question, previous_history)

                st.markdown(answer)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:
                st.error(
                    "Не удалось получить ответ от AI. "
                    "Проверь подключение и настройки."
                )

                st.exception(e)


# ОЧИСТКА ИСТОРИИ

if st.session_state.chat_history:

    if st.button("🗑 Очистить историю диалога"):
        st.session_state.chat_history = []
        st.rerun()
