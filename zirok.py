import asyncio
import random
import sqlite3
import time
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiohttp import web

TOKEN = "8831044261:AAE6ZN0RNa-lD-4SXeUWMgVciwXVLqzpMl4"

from aiogram.client.session.aiohttp import AiohttpSession

bot = Bot(token=TOKEN)
dp = Dispatcher()

conn = sqlite3.connect('zir.db')
cursor = conn.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS users
                  (user_id INTEGER PRIMARY KEY, fat INTEGER)''')
try:
    cursor.execute("ALTER TABLE users ADD COLUMN last_click REAL DEFAULT 0")
except sqlite3.OperationalError:
    pass
conn.commit()

@dp.message(Command("start"))
async def start(message: types.Message):
    kb = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="Отрастить жировые складки")],
            [types.KeyboardButton(text="Посмотреть количество жировых складок")]
        ],
        resize_keyboard=True
    )
    await message.answer("Отращивай жировые складки нажитием кнопки", reply_markup=kb)

@dp.message(lambda message: message.text == "Отрастить жировые складки")
async def grow(message: types.Message):
    skladki = random.randint(1, 5)
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    current_time = time.time()

    cursor.execute("SELECT fat, last_click FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()

    if result is None:
        cursor.execute("INSERT INTO users (user_id, fat, last_click) VALUES (?, ?, ?)", (user_id, skladki, current_time))
        conn.commit()
        await message.answer(f"{user_name} отрастил(а) {skladki} жировых складок")
    else:
        fat, last_click = result
    
        if current_time - last_click < 900:
            remaining = int(900 - (current_time - last_click))
            minutes = remaining // 60
            seconds = remaining % 60
            await message.answer(f"Ты уже отрастил(а) складки жира, подожди {minutes} мин. {seconds} сек. чтоб отращивать складки")
        else:
            new_fat = fat + skladki
            cursor.execute("UPDATE users SET fat = ?, last_click = ? WHERE user_id = ?", (new_fat, current_time, user_id))
            conn.commit()
            await message.answer(f"{user_name} отрастил(а) {skladki} жировых складок")

@dp.message(lambda message: message.text == "Посмотреть количество жировых складок")
async def check_fat(message: types.Message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    
    cursor.execute("SELECT fat FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    
    if result is None:
        await message.answer(f"У {user_name} пока 0 жировых складок. Жми 'Отрастить Жир'.")
    else:
        await message.answer(f"У {user_name} отрощенно {result[0]} жировых складок")

#Команды для группы
@dp.message(Command("otrastit_zir"))
async def otrastir_zir_group(message: types.Message):
    skladki = random.randint(1, 5)
    user_id = message.from_user.id 
    user_name = message.from_user.first_name 
    current_time = time.time()
    
    cursor.execute("SELECT fat, last_click FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    
    if result is None:
        cursor.execute("INSERT INTO users (user_id, fat, last_click) VALUES (?, ?, ?)", (user_id, skladki, current_time))
        conn.commit()
        await message.reply(f"{user_name} отрастил(а) {skladki} жировых складок")
    else:
        fat, last_click = result
        if current_time - last_click < 900:
            remaining = int(900 - (current_time - last_click))
            minutes = remaining // 60
            seconds = remaining % 60
            await message.reply(f"Ты уже отрастил(а) складки жира, подожди {minutes} мин. {seconds} сек. чтоб отращивать складки")
        else:
            new_fat = fat + skladki
            cursor.execute("UPDATE users SET fat = ?, last_click = ? WHERE user_id = ?", (new_fat, current_time, user_id))
            conn.commit()
            await message.reply(f"{user_name} отрастил(а) {skladki} жировых складок")

@dp.message(Command("show_zir"))
async def show_zir_group(message: types.Message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    
    cursor.execute("SELECT fat FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    
    if result is None:
        await message.reply(f"У {user_name} пока 0 жировых складок")
    else:
        await message.reply(f"У {user_name} отрощенно {result[0]} жировых складок")

# КОМАНДЫ ЧЕРЕЗ ТЕКСТ БЕЗ СЛЭША

@dp.message(lambda message: message.text and message.text.lower() == "отрастить жир")
async def grow_by_text(message: types.Message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    current_time = time.time()
    skladki = random.randint(1, 5)
    
    cursor.execute("SELECT fat, last_click FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    
    if result is None:
        cursor.execute("INSERT INTO users (user_id, fat, last_click) VALUES (?, ?, ?)", (user_id, skladki, current_time))
        conn.commit()
        await message.reply(f"{user_name} отрастил(а) {skladki} жировых складок")
    else:
        fat, last_click = result
        if current_time - last_click < 900:
            remaining = int(900 - (current_time - last_click))
            minutes = remaining // 60
            seconds = remaining % 60
            await message.reply(f"Ты уже отрастил(а) складки жира, подожди {minutes} мин. {seconds} сек. чтоб отращивать складки")
        else:
            new_fat = fat + skladki
            cursor.execute("UPDATE users SET fat = ?, last_click = ? WHERE user_id = ?", (new_fat, current_time, user_id))
            conn.commit()
            await message.reply(f"{user_name} отрастил(а) {skladki} жировых складок")

@dp.message(lambda message: message.text and message.text.lower() == "посмотреть жир")
async def check_by_text(message: types.Message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    
    cursor.execute("SELECT fat FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    
    if result is None:
        await message.reply(f"У {user_name} пока 0 жировых складок")
    else:
        await message.reply(f"У {user_name} отрощенно {result[0]} жировых складок")

# ПОМОЩЬ (И ЧЕРЕЗ СЛЭШ, И ЧЕРЕЗ ТЕКСТ)
@dp.message(Command("help"))
@dp.message(lambda message: message.text and message.text.lower() in ["помощь жир", "help_zir"])
async def help_command(message: types.Message):
    help_text = (
"Приветик, это бот для отращивания жировых складок \n"
"Все команды пишутся без кавычек \n\n"
"Команды:\n"
    "1. 'Отрастить жир' или '/otrastit_zir'\n"
    "2. 'Посмотреть жир' или '/show_zir'\n"
    "3. 'Помощь жир' или '/help_zir'\n"
    )
    await message.reply(help_text)

# --- ФЕЙКОВЫЙ САЙТ ДЛЯ RENDER (чтобы дали бесплатный тариф) ---
async def web_handler(request):
    return web.Response(text="Bot is running!")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', web_handler)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', 8080)
    await site.start()

async def main():
    asyncio.create_task(start_web_server()) # Запускаем фейковый сайт
    print("БОТ ЗАПУСКАЕТСЯ...")
    try:
        await dp.start_polling(bot)
    except Exception as e:
        print(f"ОШИБКА ЗАПУСКА: {e}")

if __name__ == "__main__":
    asyncio.run(main())