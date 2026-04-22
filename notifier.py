import httpx
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID

TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"


async def send_message(text: str, parse_mode: str = "HTML"):
    async with httpx.AsyncClient() as client:
        await client.post(
            f"{TELEGRAM_API}/sendMessage",
            json={
                "chat_id": TELEGRAM_CHAT_ID,
                "text": text,
                "parse_mode": parse_mode,
                "disable_web_page_preview": False,
            },
        )


async def notify_notion_saved(notion_url: str, title: str):
    await send_message(
        f"✅ <b>Treść dodana do Notion!</b>\n\n"
        f"📝 <b>{title}</b>\n\n"
        f"Sprawdź i zatwierdź w Notion, potem wygeneruj karuzelę:\n"
        f"<a href='{notion_url}'>Otwórz w Notion</a>"
    )


async def notify_canva_ready(canva_url: str, notion_url: str, title: str):
    await send_message(
        f"🎨 <b>Karuzela gotowa w Canva!</b>\n\n"
        f"📝 <b>{title}</b>\n\n"
        f"<a href='{canva_url}'>Otwórz w Canva</a>\n"
        f"<a href='{notion_url}'>Otwórz w Notion</a>"
    )
