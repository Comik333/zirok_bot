import sqlite3
from supabase import create_client, Client

# ТВОИ КЛЮЧИ SUPABASE
SUPABASE_URL = "https://idogacdfcspvthysphck.supabase.co"
SUPABASE_KEY = "sb_publishable_bFkTbY6emrEfIWvQCY118Q_6JmHj5jp"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

print("Начинаю перенос данных...")

# Подключаемся к старой базе SQLite
try:
    conn = sqlite3.connect('zir.db')
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, fat, last_click FROM users")
    users = cursor.fetchall()
    
    count = 0
    for user in users:
        user_id = user[0]
        fat = user[1]
        last_click = user[2] if user[2] is not None else 0
        
        # Записываем в Supabase
        supabase.table('users').insert({
            'user_id': user_id,
            'fat': fat,
            'last_click': last_click
        }).execute()
        count += 1
        
    print(f"УСПЕХ! Перенесено пользователей: {count}")
    
except Exception as e:
    print(f"ОШИБКА: {e}")
