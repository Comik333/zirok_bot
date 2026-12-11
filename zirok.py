import asyncio
import random
import sqlite3
import time
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiohttp import web
from supabase import create_client, Client

TOKEN = "8831044261:AAE6ZN0RNa-lD-4SXeUWMgVciwXVLqzpMl4"

SUPABASE_URL = "https://idogacdfcspvthysphck.supabase.co"
SUPABASE_KEY = "sb_publishable_bFkTbY6emrEfIWvQCY118Q_6JmHj5jp"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

from aiogram.client.session.aiohttp import AiohttpSession

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- СПИСКИ КАРТОЧЕК (КАРТИНКА + ТЕКСТ) ---
COMMON_CARDS = [
    {"img": "com1.jpg", "text": "Тебе выпала обычная карточка 'Булочка подушка'. Бонус: +7 складок жира"},
    {"img": "com2.jpg", "text": "Тебе выпала обычная карточка 'Булочка жрет дверь'. Бонус: +7 складок жира"}
] 

RARE_CARDS = [
    {"img": "rare1.jpg", "text": "Тебе выпала редкая карточка 'Мама гриб несет попу'. Бонус: +15 складок жира"},
    {"img": "rare2.jpg", "text": "Тебе выпала редкая карточка 'Зубастые Рональдо на четвереньках'. Бонус: +15 складок жира"},
    {"img": "rare3.jpg", "text": "Тебе выпала редкая карточка 'Шапка из Булочки'. Бонус: +15 складок жира"}
]

LEGENDARY_CARDS = [
    {"img": "leg1.jpg", "text": "Поздравляю, тебе выпала легендарная карточка 'Балдежная Булочка в космосе'!! Бонус: +50 складок жира"},
    {"img": "leg2.jpg", "text": "Поздравляю, тебе выпала легендарная карточка 'Булочка с космонавтами'. Бонус: +50 складок жира"},
    {"img": "leg3.mp4", "text": "Поздравляю, тебе выпала легендарная карточка 'Жирная собака, Я твоя фанатка!!'. Бонус: +50 складок жира"}
]

MYSTIC_CARDS = [
    {"img": "myst.jpg", "text": "ЧТООО, мистическая карточка 'Булочка Шарик'! Бонус: +100 складок жира"}
]

LOSS_CARDS = [
    {"img": "loss1.jpg", "text": "Тебе выпала пройгрышная карточка 'Плачущая Булочка'. -10 складок жира", "loss": 10}
]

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

    # Ищем данные в Supabase
    response = supabase.table('users').select('fat', 'last_click').eq('user_id', user_id).execute()
    result = response.data

    if not result: # Если список пустой (пользователя нет)
        # Создаем нового пользователя
        supabase.table('users').insert({
            'user_id': user_id, 
            'fat': skladki, 
            'last_click': current_time
        }).execute()
        await message.answer(f"{user_name} отрастил(а) {skladki} жировых складок")
    else:
        fat = result[0]['fat']
        last_click = result[0]['last_click']

        if current_time - last_click < 900:
            remaining = int(900 - (current_time - last_click))
            minutes = remaining // 60
            seconds = remaining % 60
            await message.answer(f"Ты уже отрастил(а) складки жира, подожди {minutes} мин. {seconds} сек. чтобы отращивать складки")
        else:
            new_fat = fat + skladki

        # --- СИСТЕМА ВЫПАДЕНИЯ КАРТОЧЕК ---
        print("ПРОВЕРКА 1: дошли до карточек")
        if random.randint(1, 100) <= 15: # 15% шанс, что карточка выпадет
            chance = random.randint(1, 130)
    
            if chance <= 60:
                card = random.choice(COMMON_CARDS)
                new_fat += 7
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])
            elif chance <= 94:
                card = random.choice(RARE_CARDS)
                new_fat += 15
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])
            elif chance <= 99:
                card = random.choice(LEGENDARY_CARDS)
                new_fat += 50
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])
            elif chance <= 100:
                card = random.choice(MYSTIC_CARDS)
                new_fat += 100
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])
            else:
                card = random.choice(LOSS_CARDS)
                new_fat -= card["loss"]
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])

        else:
            pass

            # Сохраняем обновления в Supabase
            supabase.table('users').update({
                'fat': new_fat, 
                'last_click': current_time
            }).eq('user_id', user_id).execute()
            await message.answer(f"{user_name} отрастил(а) {skladki} жировых складок")
            print("ПРОВЕРКА 2: отрправляю сообщение")

@dp.message(lambda message: message.text == "Посмотреть количество жировых складок")
async def check_fat(message: types.Message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name

    # Ищем данные в Supabase
    response = supabase.table('users').select('fat').eq('user_id', user_id).execute()
    result = response.data

    if not result:
        await message.answer(f"{user_name} пока 0 жировых складок. Жми 'Отрастить Жир'.")
    else:
        await message.answer(f"{user_name} отрощено {result[0]['fat']} жировых складок")


#Команды для группы
@dp.message(Command("otrastit_zir"))
async def otrastir_zir_group(message: types.Message):
    skladki = random.randint(1, 5)
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    current_time = time.time()

    # Ищем данные в Supabase
    response = supabase.table('users').select('fat', 'last_click').eq('user_id', user_id).execute()
    result = response.data

    if not result:
        supabase.table('users').insert({
            'user_id': user_id, 
            'fat': skladki, 
            'last_click': current_time
        }).execute()
        await message.reply(f"{user_name} отрастил(а) {skladki} жировых складок")
    else:
        fat = result[0]['fat']
        last_click = result[0]['last_click']

        if current_time - last_click < 900:
            remaining = int(900 - (current_time - last_click))
            minutes = remaining // 60
            seconds = remaining % 60
            await message.reply(f"Ты уже отрастил(а) складки жира, подожди {minutes} мин. {seconds} сек. чтобы отращивать складки")
        else:
            new_fat = fat + skladki

         # --- СИСТЕМА ВЫПАДЕНИЯ КАРТОЧЕК ---
        print("ПРОВЕРКА 1: дошли до карточек")
        if random.randint(1, 100) <= 15: # 15% шанс, что карточка выпадет
            chance = random.randint(1, 130)
    
            if chance <= 60:
                card = random.choice(COMMON_CARDS)
                new_fat += 7
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])
            elif chance <= 94:
                card = random.choice(RARE_CARDS)
                new_fat += 15
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])
            elif chance <= 99:
                card = random.choice(LEGENDARY_CARDS)
                new_fat += 50
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])
            elif chance <= 100:
                card = random.choice(MYSTIC_CARDS)
                new_fat += 100
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])
            else:
                card = random.choice(LOSS_CARDS)
                new_fat -= card["loss"]
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])

        else:
            pass
            
            supabase.table('users').update({
                'fat': new_fat, 
                'last_click': current_time
            }).eq('user_id', user_id).execute()
            await message.reply(f"{user_name} отрастил(а) {skladki} жировых складок")
            print("ПРОВЕРКА 2: отрправляю сообщение")

@dp.message(Command("show_zir"))
async def show_zir_group(message: types.Message):
    if message.reply_to_message:
        target_user = message.reply_to_message.from_user
    else:
        target_user = message.from_user

    user_id = message.from_user.id
    user_name = message.from_user.first_name

    # Ищем данные в Supabase
    response = supabase.table('users').select('fat').eq('user_id', user_id).execute()
    result = response.data

    if not result:
        await message.reply(f"У {user_name} пока 0 жировых складок")
    else:
        await message.reply(f"У {user_name} отрощено {result[0]['fat']} жировых складок")

# КОМАНДЫ ЧЕРЕЗ ТЕКСТ БЕЗ СЛЭША

@dp.message(lambda message: message.text and message.text.lower() == "отрастить жир")
async def grow_by_text(message: types.Message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    current_time = time.time()
    skladki = random.randint(1, 5)

    # Ищем данные в Supabase
    response = supabase.table('users').select('fat', 'last_click').eq('user_id', user_id).execute()
    result = response.data

    if not result:
        supabase.table('users').insert({
            'user_id': user_id, 
            'fat': skladki, 
            'last_click': current_time
        }).execute()
        await message.reply(f"{user_name} отрастил(а) {skladki} жировых складок")
    else:
        fat = result[0]['fat']
        last_click = result[0]['last_click']

        if current_time - last_click < 900:
            remaining = int(900 - (current_time - last_click))
            minutes = remaining // 60
            seconds = remaining % 60
            await message.reply(f"Ты уже отрастил(а) складки жира, подожди {minutes} мин. {seconds} сек. чтобы отращивать складки")
        else:
            new_fat = fat + skladki

        # --- СИСТЕМА ВЫПАДЕНИЯ КАРТОЧЕК ---
        print("ПРОВЕРКА 1: дошли до карточек")
        if random.randint(1, 100) <= 15: # 15% шанс, что карточка выпадет
            chance = random.randint(1, 130)
    
            if chance <= 60:
                card = random.choice(COMMON_CARDS)
                new_fat += 7
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])
            elif chance <= 94:
                card = random.choice(RARE_CARDS)
                new_fat += 15
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])
            elif chance <= 99:
                card = random.choice(LEGENDARY_CARDS)
                new_fat += 50
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])
            elif chance <= 100:
                card = random.choice(MYSTIC_CARDS)
                new_fat += 100
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])
            else:
                card = random.choice(LOSS_CARDS)
                new_fat -= card["loss"]
                if card["img"].endswith(".mp4"):
                    await message.reply_video(video=types.FSInputFile(card["img"]), caption=card["text"])
                else:
                    await message.reply_photo(photo=types.FSInputFile(card["img"]), caption=card["text"])

        else:
            pass

            supabase.table('users').update({
                'fat': new_fat, 
                'last_click': current_time
            }).eq('user_id', user_id).execute()
            await message.reply(f"{user_name} отрастил(а) {skladki} жировых складок")
            print("ПРОВЕРКА 2: отрправляю сообщение")

@dp.message(lambda message: message.text and message.text.lower() == "посмотреть жир")
async def check_by_text(message: types.Message):
    if message.reply_to_message:
        target_user = message.reply_to_message.from_user
    else:
        target_user = message.from_user

    user_id = message.from_user.id
    user_name = message.from_user.first_name

    # Ищем данные в Supabase
    response = supabase.table('users').select('fat').eq('user_id', user_id).execute()
    result = response.data

    if not result:
        await message.reply(f"У {user_name} пока 0 жировых складок")
    else:
        await message.reply(f"У {user_name} отрощено {result[0]['fat']} жировых складок")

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