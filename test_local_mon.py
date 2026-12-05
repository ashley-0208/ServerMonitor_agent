
from modules.local_monitor import (
    get_cpu_info,
    get_ram_info,
    get_disk_info,
    get_uptime,
    get_network_info,
)


def main():
    print("===== SERVER MONITOR TEST =====")

    print("\n[CPU]")
    print(get_cpu_info())

    print("\n[RAM]")
    print(get_ram_info())

    print("\n[DISK]")
    print(get_disk_info())

    print("\n[UPTIME]")
    print(get_uptime())

    print("\n[NETWORK]")
    print(get_network_info())


if __name__ == "__main__":
    main()
