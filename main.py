import logging
import re
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    CommandHandler,
    filters
)

BOT_TOKEN = "TOKEN_BOTFATHER"

BAD_ROOTS = [
    "хуй", "пизд", "еб", "бля", "сука", "мудак",
    "гандон", "шлюх", "залуп", "мраз"
]

SEXUAL_ROOTS = [
    "секс", "порн", "эрот", "оргаз",
    "интим", "гол", "наг", "аналь"
]

logging.basicConfig(level=logging.INFO)


def normalize(text: str) -> str:
    text = text.lower().replace("ё", "е")
    text = re.sub(r"[^a-zа-я0-9]", "", text)
    return text


def contains_bad_content(message) -> bool:
    if message.sticker:
        return True

    if not message.text:
        return False

    text = normalize(message.text)
    for root in BAD_ROOTS + SEXUAL_ROOTS:
        if root in text:
            return True
    return False


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Я модератор. Стикеры, мат и сексуальный контент запрещены."
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    user = update.effective_user
    chat = update.effective_chat

    if contains_bad_content(message):
        try:
            await context.bot.delete_message(chat.id, message.message_id)
            await context.bot.ban_chat_member(chat.id, user.id)
        except Exception as e:
            logging.error(e)


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))
    app.run_polling()


if __name__ == "__main__":
    main()
