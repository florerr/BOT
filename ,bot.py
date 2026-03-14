import os
 
import time
import requests
 
# Отправляет тестовое сообщение в AIP-интеграцию на сайте.
# Запуск:
#   python "bot.py"
# Токен можно хранить прямо тут в TOKEN, либо (лучше) задать переменной окружения AIP_TOKEN.
# Важно: токен для HTTP-заголовка должен содержать только ASCII-символы.

BASE = "https://neko-puk3.onrender.com"
TOKEN = "e06d95e7ba9772816517e1b8dbe4a96aa12145932da11e50"  # Вставь сюда свой AIP-токен (латиницей), если не используешь AIP_TOKEN

# Приоритет: переменная окружения AIP_TOKEN, иначе TOKEN из кода.
# Если задано FORCE_FILE_TOKEN=1, используем TOKEN из файла, даже если есть AIP_TOKEN.
force_file = (os.getenv("FORCE_FILE_TOKEN") or "").strip().lower() in ("1", "true", "yes", "on")
env_token = (os.getenv("AIP_TOKEN") or "").strip()
file_token = (TOKEN or "").strip()
token = file_token if force_file else (env_token or file_token)
token_source = "file" if (force_file or not env_token) else "env"

if not token:
    raise RuntimeError("AIP_TOKEN is not set and TOKEN is empty")

print(f"Using token source: {token_source}")

try:
    token.encode("ascii")
except UnicodeEncodeError as e:
    raise RuntimeError("AIP token must contain only ASCII characters") from e

last_err = None
for attempt in range(1, 4):
    try:
        r = requests.post(
            f"{BASE}/api/integrations/aip/incoming",
            headers={"X-AIP-Token": token},
            json={"room": "default", "message": "тест"},
            timeout=60,
        )
        print(r.status_code, r.text)
        last_err = None
        break
    except (requests.exceptions.ReadTimeout, requests.exceptions.ConnectionError) as e:
        last_err = e
        time.sleep(2 * attempt)

if last_err is not None:
    raise last_err
