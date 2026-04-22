import asyncio
import re
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

from config import TELEGRAM_TOKEN, WEBHOOK_URL
from scraper import scrape_content
from ai_processor import generate_carousel_structure
from notion_writer import save_carousel_to_notion, update_canva_link
from notifier import notify_notion_saved, notify_canva_ready

URL_REGEX = re.compile(r"https?://[^\s]+")

bot_app = Application.builder().token(TELEGRAM_TOKEN).build()


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or ""
    url_match = URL_REGEX.search(text)

    if not url_match:
        await update.message.reply_text(
            "Wyślij mi link do artykułu, postu Instagram, TikTok, LinkedIn lub YouTube!"
        )
        return

    url = url_match.group(0)
    await update.message.reply_text("⏳ Analizuję treść, poczekaj chwilę...")

    try:
        content, source_type = scrape_content(url)
        await update.message.reply_text(
            f"📖 Treść pobrana ({source_type}). Generuję strukturę karuzeli..."
        )

        carousel_data = generate_carousel_structure(content, source_type)
        await update.message.reply_text("💾 Zapisuję do Notion...")

        notion_url = save_carousel_to_notion(carousel_data, url)
        await notify_notion_saved(notion_url, carousel_data["tytul"])

    except Exception as e:
        await update.message.reply_text(
            f"❌ Błąd: {str(e)}\n\nSpróbuj z innym linkiem lub sprawdź czy jest publiczny."
        )


bot_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))


@asynccontextmanager
async def lifespan(app: FastAPI):
    await bot_app.initialize()
    if WEBHOOK_URL:
        await bot_app.bot.set_webhook(f"{WEBHOOK_URL}/webhook")
    yield
    await bot_app.shutdown()


app = FastAPI(lifespan=lifespan)


@app.post("/webhook")
async def webhook(request: Request):
    data = await request.json()
    update = Update.de_json(data, bot_app.bot)
    await bot_app.process_update(update)
    return {"ok": True}


@app.post("/notify-canva")
async def notify_canva_endpoint(request: Request):
    """Wywoływany przez Claude Code po wygenerowaniu karuzeli w Canva."""
    data = await request.json()
    canva_url = data["canva_url"]
    notion_url = data["notion_url"]
    title = data["title"]

    await notify_canva_ready(canva_url, notion_url, title)
    update_canva_link(notion_url, canva_url)

    return {"ok": True}


@app.get("/health")
async def health():
    return {"status": "ok"}
