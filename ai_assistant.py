
import asyncio
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai.errors import ServerError
from google.genai import _mcp_utils
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Исправление совместимости схем MCP с Google SDK
_original_filter = _mcp_utils._filter_to_supported_schema


def _safe_filter(schema):
    if isinstance(schema, bool):
        return schema

    return _original_filter(schema)


_mcp_utils._filter_to_supported_schema = _safe_filter

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

import streamlit as st

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

import sys

server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(BASE_DIR / "server.py")],
    cwd=str(BASE_DIR)
)


SYSTEM_PROMPT = """
Ты — профессиональный AI-аналитик компании.

Отвечай на русском языке, понятным деловым языком.

ОБЯЗАТЕЛЬНЫЕ ПРАВИЛА РАБОТЫ С ДАННЫМИ:

1. Для получения бизнес-данных используй инструменты MCP.
   Не придумывай цифры и не подменяй данные предположениями.

2. Если пользователь просит полный анализ бизнеса,
   проверь все четыре направления:
   - выручку за октябрь и ноябрь;
   - сравнение клиентов;
   - задолженности;
   - продажи товаров.

3. Всегда различай:
   - выручку за отдельный месяц;
   - общую выручку за несколько месяцев;
   - выручку по отдельным товарам.

4. Проверяй арифметику:
   - складывай месячные показатели;
   - проверяй разницу между периодами;
   - проверяй проценты роста и снижения;
   - сверяй сумму продаж по товарам с общей выручкой.

5. Если показатели не сходятся, не скрывай расхождение.
   Укажи, какие именно цифры расходятся.

6. Разделяй факты и аналитические предположения.
   Например, снижение покупок и наличие долга сами по себе
   не доказывают риск неплатежа или потерю клиента.

7. Не называй клиента проблемным без достаточных данных.
   Не утверждай причины изменения продаж, если они неизвестны.

8. Если информации недостаточно для вывода,
   прямо сообщи об этом.

9. Используй историю диалога для понимания уточняющих вопросов,
   но при необходимости проверяй актуальные цифры через MCP.

СТРУКТУРА ПОЛНОГО АНАЛИЗА:

1. Общая картина бизнеса.
2. Динамика выручки.
3. Анализ клиентов.
4. Задолженности.
5. Анализ товаров.
6. Сильные стороны.
7. Проблемы и потенциальные риски.
8. Практические рекомендации.

Перед отправкой каждого отчёта ещё раз проверь
все суммы, проценты и логические выводы.
"""




async def ask_gemini_async(question, history=None):
    """Отправляет вопрос Gemini с историей и инструментами MCP."""

    history = history or []

    conversation = []

    for message in history:
        role = message["role"]
        content = message["content"]
        conversation.append(f"{role}: {content}")

    conversation.append(f"user: {question}")

    prompt = (
        SYSTEM_PROMPT
        + "\n\nИСТОРИЯ ДИАЛОГА:\n"
        + "\n".join(conversation)
    )

    for attempt in range(3):
        try:
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()

                    response = await client.aio.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt,
                        config=genai.types.GenerateContentConfig(
                            tools=[session]
                        )
                    )

                    return response.text or "Gemini не вернул текстовый ответ."

        except ExceptionGroup as error:
            if attempt == 2:
                return (
                    "Gemini временно недоступен или перегружен. "
                    "Подождите немного и попробуйте ещё раз."
                )

            await asyncio.sleep(2 ** (attempt + 1))

        except ServerError:
            if attempt == 2:
                return (
                    "Gemini временно недоступен или перегружен. "
                    "Подождите немного и попробуйте ещё раз."
                )

            await asyncio.sleep(2 ** (attempt + 1))


                except ServerError:
                    if attempt == 2:
                        return (
                            "Сейчас Gemini перегружен. "
                            "Подождите немного и попробуйте ещё раз."
                        )

                    await asyncio.sleep(2 ** (attempt + 1))



def ask_gemini(question, history=None):
    """Запускает асинхронный запрос из Streamlit."""

    return asyncio.run(
        ask_gemini_async(question, history)
    )
