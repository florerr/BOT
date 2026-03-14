#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===========================================
  Neko Chat Bot — Умный бот для чата
===========================================

Этот бот подключается к чату Neko через WebSocket,
слушает сообщения и автоматически отвечает на них.

Поддерживает два режима:
  1. Общий чат — отвечает всем в общей комнате
  2. Личные сообщения (ЛС) — отвечает напрямую пользователю

Как запустить:
  1. Получи AIP токен на сайте (раздел "Боты")
  2. Запусти start-tust-bot.bat  ИЛИ  выполни в терминале:
       set AIP_TOKEN=твой_токен
       set BOT_NAME=имя_бота
       python smart_bot.py
"""

import asyncio        # Асинхронное программирование (нужно для WebSocket)
import websockets     # Библиотека для работы с WebSocket
import json           # Парсинг JSON сообщений от сервера
import requests       # HTTP запросы к API сервера
import os             # Чтение переменных окружения
import random         # Случайный выбор ответа
from datetime import datetime  # Для логирования времени

# ===================================================
#  НАСТРОЙКИ БОТА
#  Берутся из переменных окружения (задаются в .bat)
# ===================================================

# Адрес сервера Neko Chat
BASE = os.getenv("NEKO_BASE", "https://neko-puk3.onrender.com")

# AIP токен — уникальный ключ бота (генерируется на сайте)
TOKEN = os.getenv("AIP_TOKEN", "")

# Имя бота — будет отображаться в чате
BOT_NAME = os.getenv("BOT_NAME", "🤖 Умный Бот")

# Комната чата (default = общий чат)
ROOM = os.getenv("ROOM", "default")

# WebSocket URL (wss:// для защищённого соединения)
WS_URL = BASE.replace("https://", "wss://").replace("http://", "ws://")


# ===================================================
#  ОТВЕТЫ БОТА
#  Словарь: ключевое слово → список возможных ответов
#  Бот случайно выбирает один из вариантов
# ===================================================

RESPONSES = {
    "привет": [
        "Привет! Как дела? 👋",
        "Здравствуй! Рад тебя видеть! �",
        "Привет! Чем могу помочь?",
    ],
    "как дела": [
        "Отлично! Спасибо, что спросил! 😊",
        "Всё супер! А у тебя как?",
        "Прекрасно работаю! 🚀",
    ],
    "помощь": [
        "Я могу ответить на вопросы и поболтать! Просто напиши мне.",
        "Чем могу помочь? Задай свой вопрос!",
        "Я здесь, чтобы помочь! Что тебя интересует?",
    ],
    "спасибо": [
        "Пожалуйста! 😊",
        "Всегда рад помочь! ❤️",
        "Не за что! Обращайся!",
    ],
    "пока": [
        "До встречи! 👋",
        "Пока! Возвращайся скорее! 😊",
        "До свидания! Удачи! 🌟",
    ],
}

# Ответы когда ни одно ключевое слово не совпало
DEFAULT_RESPONSES = [
    "Интересно! Расскажи подробнее.",
    "Понял тебя! 👍",
    "Хм, дай подумать...",
    "Отличная мысль!",
    "Согласен с тобой!",
]


# ===================================================
#  ФУНКЦИИ ОТПРАВКИ СООБЩЕНИЙ
# ===================================================

def send_message_api(message, username=None):
    """
    Отправляет сообщение в ОБЩИЙ ЧАТ через API.
    
    Параметры:
      message  — текст сообщения
      username — имя отправителя (обычно имя бота)
    
    Возвращает True если успешно, False если ошибка.
    """
    if not TOKEN:
        print("❌ Токен не установлен! Установи AIP_TOKEN")
        return False
    
    try:
        # Формируем тело запроса
        payload = {
            "room": ROOM,       # Комната куда отправляем
            "message": message  # Текст сообщения
        }
        if username:
            payload["username"] = username  # Имя отправителя
        
        # Отправляем POST запрос на сервер
        response = requests.post(
            f"{BASE}/api/integrations/aip/incoming",
            headers={
                "X-AIP-Token": TOKEN,           # Токен для авторизации
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=10  # Таймаут 10 секунд
        )
        
        if response.ok:
            print(f"✅ Отправлено в чат: {message}")
            return True
        else:
            print(f"❌ Ошибка отправки: {response.status_code} {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка соединения: {e}")
        return False


def send_private_message_api(message, to_user):
    """
    Отправляет ЛИЧНОЕ СООБЩЕНИЕ конкретному пользователю через API.
    
    Параметры:
      message — текст ответа
      to_user — имя пользователя которому отвечаем
    
    Возвращает True если успешно, False если ошибка.
    """
    if not TOKEN:
        return False
    
    try:
        # Отправляем POST запрос на специальный endpoint для ЛС
        response = requests.post(
            f"{BASE}/api/integrations/aip/private",
            headers={
                "X-AIP-Token": TOKEN,
                "Content-Type": "application/json"
            },
            json={
                "to": to_user,       # Кому отправляем
                "message": message,  # Текст сообщения
                "botName": BOT_NAME  # Имя бота (отображается в чате)
            },
            timeout=10
        )
        
        if response.ok:
            print(f"✅ ЛС отправлено → {to_user}: {message}")
            return True
        else:
            print(f"❌ Ошибка ЛС: {response.status_code} {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка ЛС: {e}")
        return False


# ===================================================
#  ЛОГИКА ГЕНЕРАЦИИ ОТВЕТОВ
# ===================================================

def generate_response(text):
    """
    Генерирует ответ на сообщение пользователя.
    
    Ищет ключевые слова в тексте и возвращает
    подходящий ответ. Если ничего не найдено —
    возвращает случайный ответ из DEFAULT_RESPONSES.
    
    Параметры:
      text — текст сообщения от пользователя
    
    Возвращает строку с ответом.
    """
    text_lower = text.lower()  # Переводим в нижний регистр для сравнения
    
    # Проверяем каждое ключевое слово
    for keyword, responses in RESPONSES.items():
        if keyword in text_lower:
            return random.choice(responses)  # Случайный ответ из списка
    
    # Если ключевое слово не найдено — случайный дефолтный ответ
    return random.choice(DEFAULT_RESPONSES)


# ===================================================
#  ОСНОВНОЙ ЦИКЛ — ПОДКЛЮЧЕНИЕ И ОБРАБОТКА СООБЩЕНИЙ
# ===================================================

async def listen_and_respond():
    """
    Главная функция бота:
      1. Подключается к серверу по WebSocket
      2. Слушает все входящие сообщения
      3. Реагирует на сообщения в общем чате и ЛС
      4. При обрыве соединения — переподключается автоматически
    """
    print(f"🤖 Запуск бота: {BOT_NAME}")
    print(f"🌐 Подключение к: {WS_URL}")
    print(f"🔑 Токен: {'✅ Установлен' if TOKEN else '❌ Не установлен'}")
    print("=" * 50)
    
    # Проверяем что токен задан
    if not TOKEN:
        print("\n⚠️  ВНИМАНИЕ: Токен не установлен!")
        print("Установи переменную окружения AIP_TOKEN:")
        print('  set AIP_TOKEN="твой_токен"')
        print("  python smart_bot.py")
        return
    
    retry_count = 0    # Счётчик попыток переподключения
    max_retries = 5    # Максимум попыток перед остановкой
    
    while retry_count < max_retries:
        try:
            # Устанавливаем WebSocket соединение с сервером
            async with websockets.connect(WS_URL) as ws:
                print("✅ Подключен к чату!")
                retry_count = 0  # Сбрасываем счётчик при успешном подключении
                
                # Отправляем приветствие в общий чат
                await asyncio.sleep(1)
                send_message_api(f"Привет! Я {BOT_NAME}. Готов помочь! 🚀", BOT_NAME)
                
                # Бесконечный цикл — слушаем сообщения
                async for raw_message in ws:
                    try:
                        # Логируем сырое сообщение
                        print(f"📨 Получено: {raw_message}")
                        
                        # Парсим JSON
                        data = json.loads(raw_message)
                        print(f"📦 Распарсено: {data}")
                        
                        # -----------------------------------------------
                        # Тип 1: Обычное сообщение в общем чате
                        # -----------------------------------------------
                        if data.get("type") == "message":
                            author = data.get("author", "")
                            text = data.get("text", "")
                            
                            # Игнорируем собственные сообщения (чтобы не зациклиться)
                            if BOT_NAME in author or "🤖" in author:
                                print(f"⏭️  Пропускаем своё сообщение")
                                continue
                            
                            print(f"📥 {author}: {text}")
                            
                            # Небольшая задержка — имитация "печатает..."
                            await asyncio.sleep(random.uniform(1, 2))
                            
                            # Генерируем и отправляем ответ в общий чат
                            response = generate_response(text)
                            send_message_api(response, BOT_NAME)

                        # -----------------------------------------------
                        # Тип 2: Личное сообщение боту (из чата с ботом)
                        # -----------------------------------------------
                        elif data.get("type") == "botChatMessage":
                            to_bot = data.get("to", "")    # Кому адресовано
                            from_user = data.get("from", "")  # От кого
                            text = data.get("message", "")    # Текст

                            # Проверяем что сообщение адресовано именно нам
                            if to_bot.lower() != BOT_NAME.lower():
                                continue  # Это не нам — пропускаем

                            print(f"📩 ЛС от {from_user}: {text}")

                            # Задержка перед ответом
                            await asyncio.sleep(random.uniform(0.5, 1.5))

                            # Генерируем ответ и отправляем в ЛС
                            response = generate_response(text)
                            send_private_message_api(response, from_user)
                    
                    except json.JSONDecodeError:
                        # Сообщение не является JSON — пропускаем
                        continue
                    except Exception as e:
                        print(f"❌ Ошибка обработки сообщения: {e}")
        
        except websockets.exceptions.ConnectionClosed:
            # Соединение разорвано — пробуем переподключиться
            retry_count += 1
            print(f"🔌 Соединение закрыто. Переподключение ({retry_count}/{max_retries})...")
            await asyncio.sleep(5)  # Ждём 5 секунд перед повтором
        
        except Exception as e:
            # Другая ошибка подключения
            retry_count += 1
            print(f"❌ Ошибка подключения: {e}")
            print(f"🔄 Повторная попытка ({retry_count}/{max_retries})...")
            await asyncio.sleep(5)
    
    print("❌ Превышено количество попыток подключения. Бот остановлен.")


# ===================================================
#  ТОЧКА ВХОДА
# ===================================================

async def main():
    """Запускает бота и обрабатывает остановку по Ctrl+C"""
    try:
        await listen_and_respond()
    except KeyboardInterrupt:
        print("\n⏹️  Бот остановлен пользователем (Ctrl+C)")
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")


if __name__ == "__main__":
    # Красивый баннер при запуске
    print("""
    ╔══════════════════════════════════════╗
    ║     Neko Chat Smart Bot v1.0         ║
    ║     Умный бот для чата               ║
    ╚══════════════════════════════════════╝
    """)
    
    # Запускаем асинхронный event loop
    asyncio.run(main())
