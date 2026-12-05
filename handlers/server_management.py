
from telegram import Update
from telegram.ext import (
    ConversationHandler,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from config import ADMIN_ID
from core.database import add_server
from core.database import add_server, get_all_servers


NAME, HOST, PORT, USERNAME, PASSWORD = range(5)


async def start_add_server(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    if update.effective_user.id != ADMIN_ID:
        await query.answer("Unauthorized", show_alert=True)
        return ConversationHandler.END

    if update.effective_chat.type != "private":
        await query.answer(
            "Please use this feature in a private chat.",
            show_alert=True
        )
        return ConversationHandler.END

    await query.answer()

    context.user_data["new_server"] = {}

    await query.message.reply_text(
        "🖥 Add New Server\n\n"
        "Enter a name for this server:\n"
        "Send /cancel to cancel."
    )

    return NAME


async def receive_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["new_server"]["name"] = update.message.text.strip()

    await update.message.reply_text("Enter server IP address or hostname:")

    return HOST


async def receive_host(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["new_server"]["host"] = update.message.text.strip()

    await update.message.reply_text("Enter SSH port (default: 22):")

    return PORT


async def receive_port(update: Update, context: ContextTypes.DEFAULT_TYPE):
    value = update.message.text.strip()

    if not value.isdigit() or not 1 <= int(value) <= 65535:
        await update.message.reply_text(
            "Invalid port. Enter a number between 1 and 65535:"
        )
        return PORT

    context.user_data["new_server"]["port"] = int(value)

    await update.message.reply_text("Enter SSH username:")

    return USERNAME


async def receive_username(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["new_server"]["username"] = update.message.text.strip()

    await update.message.reply_text(
        "Enter SSH password.\n"
        "Your message will be deleted after it is received."
    )

    return PASSWORD


async def receive_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    password = update.message.text

    # Delete the message containing the password
    try:
        await update.message.delete()
    except Exception:
        context.user_data.pop("new_server", None)

        await update.effective_chat.send_message(
            "⛔ I couldn't delete your password message. "
            "Please delete it manually. Server was not saved."
        )
        return ConversationHandler.END

    server = context.user_data["new_server"]

    try:
        server_id = add_server(
            name=server["name"],
            host=server["host"],
            username=server["username"],
            port=server["port"],
            password=password,
            auth_type="password",
        )

        await update.effective_chat.send_message(
            f"✅ Server added successfully!\n\n"
            f"Name: {server['name']}\n"
            f"Host: {server['host']}\n"
            f"Port: {server['port']}\n"
            f"Username: {server['username']}\n"
            f"ID: {server_id}"
        )

    except Exception:
        await update.effective_chat.send_message(
            "⛔ Failed to save server. Check the application logs."
        )

    finally:
        context.user_data.pop("new_server", None)

    return ConversationHandler.END


async def cancel_add_server(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("new_server", None)

    await update.message.reply_text(
        "❌ Server registration cancelled."
    )

    return ConversationHandler.END


def get_server_conversation():
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(
                start_add_server,
                pattern="^add_server$"
            )
        ],
        states={
            NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_name)
            ],
            HOST: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_host)
            ],
            PORT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_port)
            ],
            USERNAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_username)
            ],
            PASSWORD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_password)
            ],
        },
        fallbacks=[
            CommandHandler("cancel", cancel_add_server)
        ],
    )
