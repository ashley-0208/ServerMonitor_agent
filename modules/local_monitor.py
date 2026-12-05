
import psutil
import platform
from datetime import timedelta
import time


def get_cpu_info():
    return {
        "usage": psutil.cpu_percent(interval=1),
        "cores": psutil.cpu_count(logical=True),
    }


def get_ram_info():
    memory = psutil.virtual_memory()

    return {
        "total": round(memory.total / (1024 ** 3), 2),
        "used": round(memory.used / (1024 ** 3), 2),
        "available": round(memory.available / (1024 ** 3), 2),
        "percent": memory.percent,
    }


def get_disk_info():
    disk = psutil.disk_usage("/" if platform.system() != "Windows" else "C:\\")

    return {
        "total": round(disk.total / (1024 ** 3), 2),
        "used": round(disk.used / (1024 ** 3), 2),
        "free": round(disk.free / (1024 ** 3), 2),
        "percent": disk.percent,
    }


def get_uptime():
    boot_time = psutil.boot_time()
    uptime_seconds = psutil.time.time() - boot_time

    return str(timedelta(seconds=int(uptime_seconds)))


def get_network_info():
    counters = psutil.net_io_counters()

    return {
        "sent_mb": round(counters.bytes_sent / (1024 ** 2), 2),
        "received_mb": round(counters.bytes_recv / (1024 ** 2), 2),
    }
