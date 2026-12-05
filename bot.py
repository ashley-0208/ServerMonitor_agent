
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
)

from config import BOT_TOKEN
from handlers.menu import start, button_handler
from core.database import init_db
from handlers.server_management import get_server_conversation


def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is missing! Check your .env file.")
    init_db()

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(get_server_conversation())
    app.add_handler(CallbackQueryHandler(button_handler))

    print("ServerBot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
