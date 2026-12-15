
import streamlit as st
import pandas as pd

from analytics import get_revenue_by_month
from customer_analytics import compare_customers
from debt_analytics import analyze_debts
from product_analytics import analyze_products
from ai_assistant import ask_gemini
from quality_check import check_business_data

from contextlib import redirect_stdout
from io import StringIO


# --------------------------------------------------
# НАСТРОЙКИ СТРАНИЦЫ
# --------------------------------------------------

st.set_page_config(
    page_title="Company AI Analyst",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# ДИЗАЙН
# --------------------------------------------------


st.markdown("""
<style>

/* Основной фон — возвращаем оливковый */
.stApp {
    background-color: #F0F0E7 !important;
    color: #59634C;
}

[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: #F0F0E7 !important;
}

/* Отступы сверху и снизу — около 1 см */
.block-container,
[data-testid="stMainBlockContainer"] {
    max-width: 1450px;
    padding-top: 38px !important;
    padding-bottom: 38px !important;
    padding-left: 2rem;
    padding-right: 2rem;
    background-color: #F0F0E7 !important;
}

/* Верхняя панель */
header[data-testid="stHeader"] {
    background: #F0F0E7 !important;
}

/* Нижняя панель */
[data-testid="stBottom"] {
    background: #F0F0E7 !important;
}

/* Заголовки */
h1, h2, h3 {
    color: #59634C !important;
    font-weight: 650 !important;
}

h1 {
    font-size: 38px !important;
}

h2 {
    font-size: 27px !important;
}

h3 {
    font-size: 21px !important;
}

/* Обычный текст */
p, label, li {
    color: #59634C;
    font-size: 16px;
    line-height: 1.6;
}

/* Карточки показателей */
[data-testid="stMetric"] {
    background: #E2E8D9 !important;
    border: 1px solid #D2DACB !important;
    border-radius: 20px !important;
    padding: 20px !important;
    box-shadow: 0 4px 12px rgba(70, 85, 60, 0.06);
}

[data-testid="stMetricValue"] {
    color: #59634C !important;
    font-weight: 750 !important;
}

[data-testid="stMetricLabel"] {
    color: #7183A0 !important;
}

/* Кнопки */
.stButton > button {
    background: #DCE7F0 !important;
    color: #59634C !important;
    border: 1px solid #C5D5E3 !important;
    border-radius: 16px !important;
    min-height: 54px !important;
    padding: 10px 18px !important;
    font-size: 16px !important;
    font-weight: 600 !important;
}

.stButton > button:hover {
    background: #C9DCEB !important;
    border-color: #AFC5D8 !important;
}

/* Карточки */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(226, 232, 217, 0.55);
    border-radius: 22px;
    border-color: #D2DACB !important;
}

/* Разделители */
hr {
    border-color: #D5DDCF !important;
}

/* Таблицы */
[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
}

/* Поле Gemini */
[data-testid="stChatInput"] {
    background: #DCE7F0 !important;
    border: 1px solid #B9CCDD !important;
    border-radius: 20px !important;
    padding: 5px !important;
    min-height: 68px !important;
    box-shadow: none !important;
}

/* Внутреннее поле */
[data-testid="stChatInput"] textarea {
    background: #59634C !important;
    color: #DCE7F0 !important;
    border-radius: 14px !important;
    font-size: 18px !important;
    min-height: 52px !important;
    padding: 12px 14px !important;
    outline: none !important;
    box-shadow: none !important;
    border: 1px solid transparent !important;
}

/* Подсказка */
[data-testid="stChatInput"] textarea::placeholder {
    color: #DCE7F0 !important;
    opacity: 1 !important;
    font-size: 17px !important;
}

/* Тонкая белая обводка при нажатии */
[data-testid="stChatInput"]:focus-within {
    border: 1px solid #FFFFFF !important;
    box-shadow: 0 0 0 1px #FFFFFF !important;
}

/* Убираем красные контуры у элементов поля */
[data-testid="stChatInput"] *:focus,
[data-testid="stChatInput"] *:focus-visible {
    outline: none !important;
}

/* Сообщения чата */
[data-testid="stChatMessage"] {
    background: rgba(220, 231, 240, 0.55);
    border-radius: 18px;
    padding: 12px;
}

/* Телефон */
@media (max-width: 768px) {

    .block-container,
    [data-testid="stMainBlockContainer"] {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        padding-top: 12px !important;
        padding-bottom: 12px !important;
    }

    [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        gap: 1rem !important;
    }

    [data-testid="column"] {
        width: 100% !important;
        flex: 1 1 100% !important;
        min-width: 100% !important;
    }

    h1 {
        font-size: 27px !important;
    }

    h2 {
        font-size: 23px !important;
    }

    h3 {
        font-size: 19px !important;
    }

    [data-testid="stMetric"] {
        padding: 16px !important;
    }

    .stButton > button {
        width: 100%;
        min-height: 54px !important;
    }
}
/* Верхний выступ: тёмно-коричневый и уменьшенный */
header[data-testid="stHeader"] {
    background: #3B3028 !important;
    height: 24px !important;
    min-height: 24px !important;
}

/* Нижний отступ: тот же цвет, меньше высота */
div[data-testid="stBottom"] {
    background: #3B3028 !important;
    padding-top: 6px !important;
    padding-bottom: 6px !important;
}

/* Тонкая рамка поля AI */
[data-testid="stChatInput"] {
    border: 1px solid #FFFFFF !important;
    box-shadow: none !important;
}

/* Убираем красную подсветку при нажатии */
[data-testid="stChatInput"]:focus-within {
    border: 1px solid #FFFFFF !important;
    box-shadow: none !important;
    outline: none !important;
}

[data-testid="stChatInput"] *,
[data-testid="stChatInput"] *:focus,
[data-testid="stChatInput"] *:focus-visible {
    outline: none !important;
    box-shadow: none !important;
}
/* Делаем нижнюю панель компактнее */
div[data-testid="stBottom"] {
    padding-top: 3px !important;
    padding-bottom: 3px !important;
}

/* Уменьшаем внешнюю голубую рамку */
[data-testid="stChatInput"] {
    min-height: 48px !important;
    padding: 2px !important;
    border: 1px solid rgba(255, 255, 255, 0.65) !important;
    border-radius: 14px !important;
    box-shadow: none !important;
}

/* Уменьшаем само поле ввода */
[data-testid="stChatInput"] textarea {
    min-height: 38px !important;
    height: 38px !important;
    padding: 7px 12px !important;
    font-size: 15px !important;
    border: none !important;
    box-shadow: none !important;
}

/* Убираем красную подсветку при нажатии */
[data-testid="stChatInput"]:focus-within {
    border: 1px solid rgba(255, 255, 255, 0.65) !important;
    box-shadow: none !important;
    outline: none !important;
}

[data-testid="stChatInput"] *:focus,
[data-testid="stChatInput"] *:focus-visible {
    outline: none !important;
    box-shadow: none !important;
}
/* Оливковый текст отчётов клиентов и задолженностей */
[data-testid="stText"] {
    color: #59634C !important;
    background-color: transparent !important;
    font-size: 16px !important;
    line-height: 1.7 !important;
}

/* Цвет текста внутри блока отчётов */
[data-testid="stText"] pre {
    color: #59634C !important;
    background-color: transparent !important;
    font-family: inherit !important;
    font-size: 16px !important;
    white-space: pre-wrap !important;
}
/* Принудительно делаем весь текст отчётов оливковым */
div[data-testid="stText"],
div[data-testid="stText"] *,
div[data-testid="stText"] pre,
div[data-testid="stText"] code {
    color: #59634C !important;
    -webkit-text-fill-color: #59634C !important;
    background: transparent !important;
    font-size: 16px !important;
    line-height: 1.7 !important;
}

/* Убираем белый фон у внутренних элементов */
div[data-testid="stText"] pre,
div[data-testid="stText"] code {
    background-color: transparent !important;
}
</style>
""", unsafe_allow_html=True)



# --------------------------------------------------
# СОСТОЯНИЕ ПРИЛОЖЕНИЯ
# --------------------------------------------------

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


# --------------------------------------------------
# ЗАГОЛОВОК
# --------------------------------------------------

st.title("Company AI Analyst")

st.subheader("Панель управления бизнес-аналитикой")

st.write(
    "Интеллектуальный помощник для анализа "
    "и управления показателями компании."
)

st.divider()


# --------------------------------------------------
# ГЛАВНАЯ ПАНЕЛЬ
# --------------------------------------------------

left_col, right_col = st.columns(2, gap="large")


# --------------------------------------------------
# ЛЕВАЯ ЧАСТЬ — ПОКАЗАТЕЛИ
# --------------------------------------------------

with left_col:

    with st.container(border=True):

        st.header("Показатели компании")

        st.metric("Общая выручка", "247 500 ₽")

        st.metric("Задолженность", "50 000 ₽")

        st.metric("Количество клиентов", "3")

        st.divider()

        st.subheader("Динамика выручки")

        try:
            october = get_revenue_by_month("10")
            november = get_revenue_by_month("11")

            chart_data = pd.DataFrame({
                "Месяц": ["Октябрь", "Ноябрь"],
                "Выручка": [october, november]
            })

            st.bar_chart(
                chart_data,
                x="Месяц",
                y="Выручка"
            )

            difference = november - october

            if october > 0:
                growth = difference / october * 100
                st.write(
                    f"Изменение выручки: {growth:+.1f}%"
                )

        except Exception:
            st.info("График выручки пока недоступен.")



# --------------------------------------------------
# ПРАВАЯ ЧАСТЬ — ОТЧЁТЫ
# --------------------------------------------------

with right_col:

    with st.container(border=True):

        st.header("Аналитические отчёты")

        st.write("Выбери направление для анализа:")

        # АНАЛИЗ ВЫРУЧКИ
        if st.button("📈 Анализ выручки", use_container_width=True):
            new_state = not st.session_state.revenue

            for report in reports:
                st.session_state[report] = False

            st.session_state.revenue = new_state

        if st.session_state.revenue:

            st.subheader("📈 Отчёт по выручке")

            try:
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

                st.bar_chart(
                    chart_data,
                    x="Месяц",
                    y="Выручка"
                )

            except Exception as e:
                st.error("Не удалось получить отчёт по выручке.")
                st.exception(e)

        st.divider()

        # АНАЛИЗ ЗАДОЛЖЕННОСТЕЙ
        if st.button("💰 Анализ задолженностей", use_container_width=True):
            new_state = not st.session_state.debts

            for report in reports:
                st.session_state[report] = False

            st.session_state.debts = new_state

        if st.session_state.debts:

            st.subheader("💰 Отчёт по задолженностям")

            try:
                output = StringIO()

                with redirect_stdout(output):
                    analyze_debts()

                st.text(output.getvalue())

            except Exception as e:
                st.error("Не удалось сформировать отчёт по задолженностям.")
                st.exception(e)

        st.divider()

        # АНАЛИЗ КЛИЕНТОВ
        if st.button("👥 Анализ клиентов", use_container_width=True):
            new_state = not st.session_state.customers

            for report in reports:
                st.session_state[report] = False

            st.session_state.customers = new_state

        if st.session_state.customers:

            st.subheader("👥 Отчёт по клиентам")

            try:
                output = StringIO()

                with redirect_stdout(output):
                    compare_customers()

                st.text(output.getvalue())

            except Exception as e:
                st.error("Не удалось сформировать отчёт по клиентам.")
                st.exception(e)

        st.divider()

        # АНАЛИЗ ТОВАРОВ
        if st.button("📦 Анализ товаров", use_container_width=True):
            new_state = not st.session_state.products

            for report in reports:
                st.session_state[report] = False

            st.session_state.products = new_state

        if st.session_state.products:

            st.subheader("📦 Отчёт по товарам")

            try:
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

                    st.dataframe(
                        df,
                        use_container_width=True
                    )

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

            except Exception as e:
                st.error("Не удалось сформировать отчёт по товарам.")
                st.exception(e)


# --------------------------------------------------
# ПОЛНЫЙ АНАЛИЗ БИЗНЕСА
# --------------------------------------------------

st.divider()

with st.container(border=True):

    st.header("Полный анализ бизнеса")

    st.write(
        "Python проверит данные компании, "
        "а Gemini подготовит подробный аналитический отчёт "
        "по четырём направлениям."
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

                with st.spinner(
                    "Python проверил данные. Gemini готовит отчёт..."
                ):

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


# --------------------------------------------------
# РЕЗУЛЬТАТ ПРОВЕРКИ PYTHON
# --------------------------------------------------

if st.session_state.quality_report:

    st.divider()
    st.header("🛡 Контроль качества данных")

    quality = st.session_state.quality_report

    if quality["success"]:
        st.success(
            "Python проверил данные. Расхождений не обнаружено."
        )
    else:
        st.error("Python обнаружил ошибки в данных.")

    for name, value in quality["results"].items():

        if isinstance(value, (int, float)):
            st.write(f"**{name}:** {value:,.0f} ₽")
        else:
            st.write(f"**{name}:** {value}")

    for error in quality["errors"]:
        st.warning(error)


# --------------------------------------------------
# РЕЗУЛЬТАТ ПОЛНОГО АНАЛИЗА GEMINI
# --------------------------------------------------

if st.session_state.full_analysis:

    st.divider()
    st.header("Результаты полного анализа")

    st.markdown(st.session_state.full_analysis)


# --------------------------------------------------
# ЧАТ GEMINI
# --------------------------------------------------

st.divider()

st.header("Gemini — AI-аналитик")

st.write(
    "Задавай вопросы о выручке, клиентах, товарах "
    "и задолженностях компании."
)


# История диалога

for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Новый вопрос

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

                answer = ask_gemini(
                    question,
                    previous_history
                )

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


# Очистка истории

if st.session_state.chat_history:

    if st.button("Очистить историю диалога"):
        st.session_state.chat_history = []
        st.rerun()
