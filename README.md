# ServerBot 🚀

A Telegram-based server monitoring bot built with Python.

ServerBot is a learning project designed to monitor and manage multiple Linux servers through SSH, with Telegram as its primary interface.

## Features

- Telegram bot with inline keyboard interface
- Local system monitoring (CPU, RAM, Disk, Network, Uptime)
- Add and store multiple servers
- SQLite database for server information
- Encrypted storage of SSH passwords
- SSH connection and remote command execution
- SSH host key verification

## Technologies

- Python 3.12
- python-telegram-bot
- Paramiko
- psutil
- SQLite
- Cryptography (Fernet)
- python-dotenv

## Project Structure

```text
ServerBot/
├── core/
│   ├── database.py
│   └── encryption.py
├── handlers/
│   ├── menu.py
│   └── server_management.py
├── modules/
│   ├── local_monitor.py
│   └── remote_monitor.py
├── data/
├── logs/
├── bot.py
├── config.py
├── requirements.txt
└── .env
```

## Installation

1. Clone the repository:

```bash
git clone (https://github.com/ashley-0208/ServerMonitor_agent)
cd ServerBot
```

2. Create a virtual environment:

```bash
python -m venv .venv
```

3. Activate the environment and install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a `.env` file:

```env
BOT_TOKEN=your_telegram_bot_token
ADMIN_ID=your_telegram_user_id
ENCRYPTION_KEY=your_fernet_key
```

5. Run the bot:

```bash
python bot.py
```

## Security Notes

- Never commit `.env` or database files.
- SSH passwords are encrypted before being stored.
- The Fernet encryption key must be kept secure.
- SSH host keys are verified before connecting.

## Project Status

Currently under development.

More features, including server selection and remote monitoring through Telegram, are planned.

---

**Author:** ashley  
**Project:** ServerBot
