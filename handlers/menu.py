
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
import asyncio

from modules.local_monitor import (
    get_cpu_info,
    get_ram_info,
    get_disk_info,
    get_uptime,
    get_network_info,
)
from config import ADMIN_ID


def get_main_menu_keyboard():
    keyboard = [
        [InlineKeyboardButton("🖥 Server Status", callback_data="status")],
        [
            InlineKeyboardButton("⚙️ CPU", callback_data="cpu"),
            InlineKeyboardButton("🧠 RAM", callback_data="ram"),
        ],
        [
            InlineKeyboardButton("💾 Disk", callback_data="disk"),
            InlineKeyboardButton("🌐 Network", callback_data="network"),
        ],
        [InlineKeyboardButton("⏱ Uptime", callback_data="uptime")],
        [InlineKeyboardButton("➕ Add Server", callback_data="add_server")],
        [InlineKeyboardButton("🗄 My Servers", callback_data="my_servers")],
    ]

    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text(
            "⛔ You are not authorized to use this bot."
        )
        return

    await update.message.reply_text(
        "Welcome to ServerBot! 🚀\n\nChoose an option:",
        reply_markup=get_main_menu_keyboard()
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    if update.effective_user.id != ADMIN_ID:
        await query.answer(
            "⛔ You are not authorized to use this bot.",
            show_alert=True
        )
        return

    await query.answer()

    if query.data == "back":
        await query.edit_message_reply_markup(reply_markup=None)

        await query.message.reply_text(
            "Welcome to ServerBot! 🚀\n\nChoose an option:",
            reply_markup=get_main_menu_keyboard()
        )
        return

    data = query.data

    if data == "status":
        cpu, ram, disk, uptime = await asyncio.gather(
            asyncio.to_thread(get_cpu_info),
            asyncio.to_thread(get_ram_info),
            asyncio.to_thread(get_disk_info),
            asyncio.to_thread(get_uptime),
        )

        message = (
            "🖥 SERVER STATUS\n\n"
            f"⚙️ CPU: {cpu['usage']}%\n"
            f"🧠 RAM: {ram['percent']}%\n"
            f"💾 Disk: {disk['percent']}%\n"
            f"⏱ Uptime: {uptime}"
        )

    elif data == "cpu":
        cpu = await asyncio.to_thread(get_cpu_info)

        message = (
            "⚙️ CPU INFORMATION\n\n"
            f"Usage: {cpu['usage']}%\n"
            f"Logical Cores: {cpu['cores']}"
        )

    elif data == "ram":
        ram = await asyncio.to_thread(get_ram_info)

        message = (
            "🧠 RAM INFORMATION\n\n"
            f"Total: {ram['total']} GB\n"
            f"Used: {ram['used']} GB\n"
            f"Available: {ram['available']} GB\n"
            f"Usage: {ram['percent']}%"
        )

    elif data == "disk":
        disk = await asyncio.to_thread(get_disk_info)

        message = (
            "💾 DISK INFORMATION\n\n"
            f"Total: {disk['total']} GB\n"
            f"Used: {disk['used']} GB\n"
            f"Free: {disk['free']} GB\n"
            f"Usage: {disk['percent']}%"
        )

    elif data == "uptime":
        uptime = await asyncio.to_thread(get_uptime)

        message = (
            "⏱ SYSTEM UPTIME\n\n"
            f"{uptime}"
        )

    elif data == "network":
        network = await asyncio.to_thread(get_network_info)

        message = (
            "🌐 NETWORK INFORMATION\n\n"
            f"Total Sent: {network['sent_mb']} MB\n"
            f"Total Received: {network['received_mb']} MB"
        )

    else:
        message = "Unknown command!"

    keyboard = [
        [InlineKeyboardButton("🔙 Back to Main Menu", callback_data="back")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        text=message,
        reply_markup=reply_markup
    )

