import os
 
import time
import requests
from typing import Optional
 
# Отправляет тестовое сообщение в AIP-интеграцию на сайте.
# Запуск:
#   python "bot.py"
# Токен можно хранить прямо тут в TOKEN, либо (лучше) задать переменной окружения AIP_TOKEN.
# Важно: токен для HTTP-заголовка должен содержать только ASCII-символы.

BASE = (os.getenv("NEKO_BASE") or "http://localhost:3000").strip().rstrip("/")
TOKEN = (os.getenv("AIP_TOKEN") or "").strip()
BOT_NAME = (os.getenv("AIP_BOT_NAME") or "HelloBot").strip() or "HelloBot"
ROOM = (os.getenv("AIP_ROOM") or "default").strip() or "default"
MESSAGE = (os.getenv("AIP_MESSAGE") or "hello world").strip() or "hello world"

def ensure_ascii_token(value: str) -> None:
    try:
        value.encode("ascii")
    except UnicodeEncodeError as e:
        raise RuntimeError("AIP token must contain only ASCII characters") from e


def create_bot(name: str) -> str:
    r = requests.post(
        f"{BASE}/api/integrations/aip/bots",
        headers={"content-type": "application/json"},
        json={"name": name},
        timeout=60,
    )
    data = r.json() if r.headers.get("content-type", "").startswith("application/json") else None
    if not r.ok or not (data and data.get("success") and data.get("bot") and data["bot"].get("token")):
        raise RuntimeError(f"Failed to create AIP bot: {r.status_code} {r.text}")
    return str(data["bot"]["token"]).strip()


def send_message(token: str, room: str, message: str, username: Optional[str] = None) -> requests.Response:
    ensure_ascii_token(token)
    payload = {"room": room, "message": message}
    if username:
        payload["username"] = username
    return requests.post(
        f"{BASE}/api/integrations/aip/incoming",
        headers={"X-AIP-Token": token, "content-type": "application/json"},
        json=payload,
        timeout=60,
    )

last_err = None
for attempt in range(1, 4):
    try:
        token = TOKEN or create_bot(BOT_NAME)
        token_source = "env" if TOKEN else "created"
        print(f"BASE={BASE}")
        print(f"BOT_NAME={BOT_NAME}")
        print(f"ROOM={ROOM}")
        print(f"TOKEN_SOURCE={token_source}")

        r = send_message(token=token, room=ROOM, message=MESSAGE, username=BOT_NAME)
        print(r.status_code, r.text)
        last_err = None
        break
    except (requests.exceptions.ReadTimeout, requests.exceptions.ConnectionError) as e:
        last_err = e
        time.sleep(2 * attempt)

if last_err is not None:
    raise last_err
