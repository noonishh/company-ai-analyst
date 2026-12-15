
import asyncio
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import _mcp_utils
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Обход ошибки обработки MCP-схемы в Google SDK
_original_filter = _mcp_utils._filter_to_supported_schema

def _safe_filter(schema):
    if isinstance(schema, bool):
        return schema
    return _original_filter(schema)

_mcp_utils._filter_to_supported_schema = _safe_filter

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

client = genai.Client()

server_params = StdioServerParameters(
    command="py",
    args=["-3.13", str(BASE_DIR / "server.py")]
)


async def main():
    print("Подключаемся к MCP-серверу...")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()

            print("\nНАЙДЕННЫЕ ИНСТРУМЕНТЫ:")
            for tool in tools.tools:
                print("-", tool.name)

            print("\nОтправляем вопрос Gemini...")

            response = await client.aio.models.generate_content(
                model="gemini-3.5-flash-lite",
              contents=(
    "Покажи задолженности всех клиентов. "
    "Укажи сумму долга каждого клиента, "
    "общую задолженность компании и крупнейшего должника. "
    "Используй инструмент анализа задолженностей."
),
                config=genai.types.GenerateContentConfig(
                    tools=[session]
                )
            )

            print("\nОТВЕТ GEMINI:")
            print(response.text)


if __name__ == "__main__":
    asyncio.run(main())
