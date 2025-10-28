from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command  # <-- импорт фильтра Command
from aiogram.types import ReplyKeyboardRemove
import asyncio
import httpx
import os
from dotenv import load_dotenv
import logging

load_dotenv()

API_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://localhost:8000/auth/register")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

user_data = {}

# ---------------- Шаг 1: обработка /start ----------------
@dp.message(Command("start"))  # <-- здесь фильтр Command
async def cmd_start(message: types.Message):
    user_data[message.from_user.id] = {}
    await message.reply("Привет! Введите ваш email для регистрации:")

# ---------------- Шаг 2: получение email ----------------
@dp.message(lambda m: "email" not in user_data.get(m.from_user.id, {}))
async def get_email(message: types.Message):
    user_data[message.from_user.id]["email"] = message.text
    await message.reply("Отлично! Теперь введите пароль:")

# ---------------- Шаг 3: получение пароля и регистрация ----------------
@dp.message(lambda m: "email" in user_data.get(m.from_user.id, {}) and
                        "password" not in user_data.get(m.from_user.id, {}))
async def get_password(message: types.Message):
    user_data[message.from_user.id]["password"] = message.text
    telegram_user = message.from_user

    payload = {
        "email": user_data[telegram_user.id]["email"],
        "password": user_data[telegram_user.id]["password"],
        "username": telegram_user.username or telegram_user.full_name,
        "full_name": telegram_user.full_name,
        "telegram_id": str(telegram_user.id),
        "role": "student"
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(AUTH_SERVICE_URL, json=payload)
            if response.status_code == 201:
                await message.reply("Регистрация прошла успешно! ✅", reply_markup=ReplyKeyboardRemove())
            else:
                await message.reply(f"Ошибка при регистрации: {response.text}", reply_markup=ReplyKeyboardRemove())
        except Exception as e:
            await message.reply(f"Не удалось подключиться к серверу: {e}", reply_markup=ReplyKeyboardRemove())

    user_data.pop(telegram_user.id, None)

# ---------------- Проверка соединения с Telegram ----------------
async def on_startup():
    me = await bot.get_me()
    print(f"Bot connected: {me.username} - {me.id}")

# ---------------- Основная функция ----------------
async def main():
    await on_startup()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
