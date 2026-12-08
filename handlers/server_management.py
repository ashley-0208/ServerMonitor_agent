
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ConversationHandler,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from config import ADMIN_ID

from core.database import (
    add_server,
    get_all_servers,
    get_server,
    delete_server,
    update_server,
)


NAME, HOST, PORT, USERNAME, PASSWORD = range(5)
EDIT_NAME, EDIT_HOST, EDIT_PORT, EDIT_USERNAME, EDIT_PASSWORD = range(5, 10)


def get_main_menu_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "🏠 Main Menu",
                callback_data="back"
            )
        ]
    ])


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
            f"ID: {server_id}",
            reply_markup=get_main_menu_keyboard()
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
        "❌ Server registration cancelled.",
        reply_markup=get_main_menu_keyboard()
    )

    return ConversationHandler.END


async def show_servers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if update.effective_user.id != ADMIN_ID:
        await query.answer("Unauthorized", show_alert=True)
        return

    servers = get_all_servers()

    if not servers:
        await query.message.reply_text(
            "🗄 No servers registered yet."
        )
        return

    keyboard = []

    for server in servers:
        keyboard.append([
            InlineKeyboardButton(
                f"🖥 {server['name']}",
                callback_data=f"server_{server['id']}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton("🔙 Back to Main Menu", callback_data="back")
    ])

    await query.message.reply_text(
        "🗄 Your Registered Servers:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def show_server_details(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    if update.effective_user.id != ADMIN_ID:
        await query.answer("Unauthorized", show_alert=True)
        return

    await query.answer()

    server_id = int(query.data.split("_")[1])
    server = get_server(server_id)

    if not server:
        await query.edit_message_text("❌ Server not found.")
        return

    message = (
        f"🖥 Server Details\n\n"
        f"Name: {server['name']}\n"
        f"Host: {server['host']}\n"
        f"Port: {server['port']}\n"
        f"Username: {server['username']}\n"
        f"Authentication: {server['auth_type']}\n"
        f"ID: {server['id']}"
    )

    keyboard = [
        [
            InlineKeyboardButton(
                "🔙 Back to Servers",
                callback_data="my_servers"
            )
        ],
        [
            InlineKeyboardButton(
                "✏️ Edit Server",
                callback_data=f"edit_server_{server['id']}"
            )
        ],
        [
            InlineKeyboardButton(
                "🗑 Delete Server",
                callback_data=f"delete_server_{server['id']}"
            )
        ]
    ]

    await query.edit_message_text(
        text=message,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def confirm_delete_server(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    if update.effective_user.id != ADMIN_ID:
        await query.answer("Unauthorized", show_alert=True)
        return

    await query.answer()

    server_id = int(query.data.split("_")[2])
    server = get_server(server_id)

    if not server:
        await query.edit_message_text("❌ Server not found.")
        return

    keyboard = [
        [
            InlineKeyboardButton(
                "✅ Yes, Delete",
                callback_data=f"delete_confirm_{server_id}"
            ),
            InlineKeyboardButton(
                "❌ Cancel",
                callback_data=f"server_{server_id}"
            ),
        ]
    ]

    await query.edit_message_text(
        f"⚠️ Are you sure you want to delete this server?\n\n"
        f"Name: {server['name']}\n"
        f"Host: {server['host']}\n\n"
        f"This action cannot be undone.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def delete_server_confirmed(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    if update.effective_user.id != ADMIN_ID:
        await query.answer("Unauthorized", show_alert=True)
        return

    await query.answer()

    server_id = int(query.data.split("_")[2])

    server = get_server(server_id)

    if not server:
        await query.edit_message_text("❌ Server not found.")
        return

    deleted = delete_server(server_id)

    if deleted:
        await query.edit_message_text(
            f"✅ Server deleted successfully!\n\n"
            f"Name: {server['name']}\n"
            f"Host: {server['host']}",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "🗄 Back to Servers",
                        callback_data="my_servers"
                    )
                ]
            ])
        )
    else:
        await query.edit_message_text("❌ Failed to delete server.")


async def start_edit_server(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    if update.effective_user.id != ADMIN_ID:
        await query.answer("Unauthorized", show_alert=True)
        return ConversationHandler.END

    await query.answer()

    server_id = int(query.data.split("_")[2])
    server = get_server(server_id)

    if not server:
        await query.message.reply_text("❌ Server not found.")
        return ConversationHandler.END

    context.user_data["edit_server"] = {
        "id": server_id,
        "name": server["name"],
        "host": server["host"],
        "port": server["port"],
        "username": server["username"],
    }

    await query.message.reply_text(
        f"✏️ Editing Server: {server['name']}\n\n"
        f"Current name: {server['name']}\n"
        "Enter the new name or send /skip to keep the current one.\n"
        "Send /cancel to cancel."
    )

    return EDIT_NAME


async def receive_edit_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    value = update.message.text.strip()

    if not value:
        await update.message.reply_text("Name cannot be empty. Enter a new name:")
        return EDIT_NAME

    context.user_data["edit_server"]["name"] = value

    await update.message.reply_text(
        f"Current host: {context.user_data['edit_server']['host']}\n"
        "Enter the new IP/hostname or send /skip to keep the current one."
    )

    return EDIT_HOST


async def skip_edit_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Current host: {context.user_data['edit_server']['host']}\n"
        "Enter the new IP/hostname or send /skip to keep the current one."
    )

    return EDIT_HOST


async def receive_edit_host(update: Update, context: ContextTypes.DEFAULT_TYPE):
    value = update.message.text.strip()

    if not value:
        await update.message.reply_text("Host cannot be empty. Enter a new host:")
        return EDIT_HOST

    context.user_data["edit_server"]["host"] = value

    await update.message.reply_text(
        f"Current port: {context.user_data['edit_server']['port']}\n"
        "Enter the new SSH port or send /skip to keep the current one."
    )

    return EDIT_PORT


async def skip_edit_host(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Current port: {context.user_data['edit_server']['port']}\n"
        "Enter the new SSH port or send /skip to keep the current one."
    )

    return EDIT_PORT


async def receive_edit_port(update: Update, context: ContextTypes.DEFAULT_TYPE):
    value = update.message.text.strip()

    if not value.isdigit() or not 1 <= int(value) <= 65535:
        await update.message.reply_text(
            "Invalid port. Enter a number between 1 and 65535:"
        )
        return EDIT_PORT

    context.user_data["edit_server"]["port"] = int(value)

    await update.message.reply_text(
        f"Current username: {context.user_data['edit_server']['username']}\n"
        "Enter the new SSH username or send /skip to keep the current one."
    )

    return EDIT_USERNAME


async def skip_edit_port(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Current username: {context.user_data['edit_server']['username']}\n"
        "Enter the new SSH username or send /skip to keep the current one."
    )

    return EDIT_USERNAME


async def receive_edit_username(update: Update, context: ContextTypes.DEFAULT_TYPE):
    value = update.message.text.strip()

    if not value:
        await update.message.reply_text(
            "Username cannot be empty. Enter a new username:"
        )
        return EDIT_USERNAME

    context.user_data["edit_server"]["username"] = value

    await update.message.reply_text(
        "Enter the new SSH password or send /skip to keep the current password."
    )

    return EDIT_PASSWORD


async def skip_edit_username(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Enter the new SSH password or send /skip to keep the current password."
    )

    return EDIT_PASSWORD


async def finish_edit_server(update: Update, context: ContextTypes.DEFAULT_TYPE, password=None):
    server = context.user_data["edit_server"]

    try:
        updated = update_server(
            server_id=server["id"],
            name=server["name"],
            host=server["host"],
            username=server["username"],
            port=server["port"],
            password=password,
        )

        if updated:
            await update.effective_chat.send_message(
                f"✅ Server updated successfully!\n\n"
                f"Name: {server['name']}\n"
                f"Host: {server['host']}\n"
                f"Port: {server['port']}\n"
                f"Username: {server['username']}\n"
                f"ID: {server['id']}",
                reply_markup=get_main_menu_keyboard()
            )
        else:
            await update.effective_chat.send_message(
                "❌ Server not found. Update failed."
            )

    except Exception:
        await update.effective_chat.send_message(
            "❌ Failed to update server. Check application logs."
        )

    finally:
        context.user_data.pop("edit_server", None)

    return ConversationHandler.END


async def receive_edit_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    password = update.message.text

    try:
        await update.message.delete()
    except Exception:
        await update.effective_chat.send_message(
            "⛔ Couldn't delete your password message. "
            "Please delete it manually. Update cancelled."
        )
        context.user_data.pop("edit_server", None)
        return ConversationHandler.END

    return await finish_edit_server(update, context, password)


async def skip_edit_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    return await finish_edit_server(update, context)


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


async def cancel_edit_server(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("edit_server", None)

    await update.message.reply_text(
        "❌ Server editing cancelled.",
        reply_markup=get_main_menu_keyboard()
    )

    return ConversationHandler.END


def get_edit_server_conversation():
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(
                start_edit_server,
                pattern=r"^edit_server_\d+$"
            )
        ],
        states={
            EDIT_NAME: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_name
                ),
                CommandHandler("skip", skip_edit_name),
            ],

            EDIT_HOST: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_host
                ),
                CommandHandler("skip", skip_edit_host),
            ],

            EDIT_PORT: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_port
                ),
                CommandHandler("skip", skip_edit_port),
            ],

            EDIT_USERNAME: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_username
                ),
                CommandHandler("skip", skip_edit_username),
            ],

            EDIT_PASSWORD: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_password
                ),
                CommandHandler("skip", skip_edit_password),
            ],
        },
        fallbacks=[
            CommandHandler("cancel", cancel_edit_server)
        ],
    )
