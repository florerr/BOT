# 🤖 Python Bot для Neko Chat

Умный бот с API токеном для отправки сообщений в чат.

## Быстрый старт

### 1. Получи токен
Открой: https://neko-puk3.onrender.com/home/home.html
- Найди блок "AIP токен (для Python)"
- Введи имя бота
- Нажми "Сгенерировать"
- Скопируй токен

### 2. Запусти бота

**Windows:**
```powershell
cd бот
$env:NEKO_BASE = "https://neko-puk3.onrender.com"
$env:AIP_TOKEN = "твой_токен"
python smart_bot.py
```

**Linux/Mac:**
```bash
cd бот
export NEKO_BASE="https://neko-puk3.onrender.com"
export AIP_TOKEN="твой_токен"
python3 smart_bot.py
```

## Файлы

- `smart_bot.py` - умный бот (рекомендуется)
- `bot.py` - простой бот для одного сообщения
- `requirements.txt` - зависимости
- `start_smart_bot.bat` - запуск на Windows

## Возможности

- ✅ Подключение через WebSocket
- ✅ Чтение сообщений из чата
- ✅ Ответы на ключевые слова
- ✅ Автоматическое переподключение
- ✅ Работает локально и на продакшене

## Ключевые слова

Бот отвечает на:
- "привет" → приветствие
- "как дела" → ответ о состоянии
- "помощь" → предложение помощи
- "спасибо" → благодарность
- "пока" → прощание

## API Endpoint

```
POST /api/integrations/aip/incoming
Headers: X-AIP-Token: ваш_токен
Body: {
  "room": "default",
  "message": "текст сообщения",
  "username": "Имя бота"
}
```

## Настройки

Переменные окружения:
- `NEKO_BASE` - адрес сайта
- `AIP_TOKEN` - токен бота (обязательно)
- `BOT_NAME` - имя бота
- `ROOM` - комната чата

## Примеры

**Отправка сообщения через API:**
```python
import requests

response = requests.post(
    "https://neko-puk3.onrender.com/api/integrations/aip/incoming",
    headers={"X-AIP-Token": "ваш_токен"},
    json={
        "room": "default",
        "message": "Привет из Python!",
        "username": "Мой Бот"
    }
)
```

**Умный бот с ответами:**
```python
# Уже реализовано в smart_bot.py
# Просто запусти его!
```

## Troubleshooting

**Ошибка "Invalid token":**
- Проверь, что токен правильный
- Сгенерируй новый токен на сайте

**Бот не подключается:**
- Проверь интернет
- Проверь, что сайт работает

**Сообщения не отображаются:**
- Обнови страницу чата (F5)
- Проверь, что бот запущен

## Создано для Neko Chat 🐱
