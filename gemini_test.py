
from dotenv import load_dotenv
from google import genai

# Загружаем ключ из файла .env
load_dotenv()

# Подключаем Gemini
client = genai.Client()

# Отправляем вопрос
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Привет! Ответь по-русски: ты работаешь?"
)

print("ОТВЕТ GEMINI:")
print(response.text)
