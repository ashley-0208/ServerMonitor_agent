
import os
from pathlib import Path

from dotenv import load_dotenv

# مسیر اصلی پروژه
BASE_DIR = Path(__file__).resolve().parent

# خواندن متغیرهای محیطی از فایل .env
load_dotenv(BASE_DIR / ".env")

# تنظیمات ربات تلگرام
BOT_TOKEN = os.getenv("BOT_TOKEN")
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY")

ADMIN_ID = os.getenv("ADMIN_ID")
ADMIN_ID = int(ADMIN_ID) if ADMIN_ID else None

# مسیر دیتابیس
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DATABASE_PATH = DATA_DIR / "serverbot.db"

# مسیر کلید SSH (فعلاً اختیاری)
SSH_KEY_PATH = os.getenv("SSH_KEY_PATH")
