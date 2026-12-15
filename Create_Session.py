
from telethon.sync import TelegramClient
from telethon.sessions import StringSession

api_id = int(input("Enter Telegram API ID: "))
api_hash = input("Enter Telegram API HASH: ").strip()

with TelegramClient(StringSession(), api_id, api_hash) as client:
    me = client.get_me()
    print(f"\nLogged in as: {me.id}")
    session = client.session.save()
    with open("telegram_session_secret.txt", "w", encoding="utf-8") as f:
        f.write(session)
    print("Session saved to telegram_session_secret.txt")
