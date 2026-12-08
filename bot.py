
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
)

from config import BOT_TOKEN
from handlers.menu import start, button_handler
from core.database import init_db

from handlers.server_management import (
    get_server_conversation,
    get_edit_server_conversation,
    show_servers,
    show_server_details,
    confirm_delete_server,
    delete_server_confirmed,
)


def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is missing! Check your .env file.")
    init_db()

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(get_server_conversation())
    app.add_handler(get_edit_server_conversation())

    app.add_handler(
        CallbackQueryHandler(show_servers, pattern="^my_servers$"))
    app.add_handler(
        CallbackQueryHandler(
            show_server_details,
            pattern=r"^server_\d+$"
        )
    )
    app.add_handler(
        CallbackQueryHandler(
            confirm_delete_server,
            pattern=r"^delete_server_\d+$"
        )
    )

    app.add_handler(
        CallbackQueryHandler(
            delete_server_confirmed,
            pattern=r"^delete_confirm_\d+$"
        )
    )
    app.add_handler(CallbackQueryHandler(button_handler))  # handler عمومی

    print("ServerBot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
