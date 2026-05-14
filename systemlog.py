import csv
from datetime import datetime
import psutil
import subprocess

BASE = "/home/kazu/vocaloid/"

CSV_FILE = BASE + "system_log.csv"
SYSLOG_FILE = BASE + "syslog_tail.log"
DMESG_FILE = BASE + "dmesg_tail.log"

def get_cpu_temp():
    with open("/sys/class/thermal/thermal_zone0/temp") as f:
        return int(f.read()) / 1000

def get_cpu_usage():
    return psutil.cpu_percent(interval=1)

def get_memory_usage():
    return psutil.virtual_memory().percent

def get_disk_usage():
    return psutil.disk_usage("/").percent

def get_syslog_tail():
    out = subprocess.check_output(
        "journalctl -n 20 --no-pager --output=short",
        shell=True,
        text=True
    )
    return out

def get_dmesg_tail():
    out = subprocess.check_output("dmesg | tail -n 20", shell=True, text=True)
    return out

# 🔥 使用率（Use%）と残りMB（小数点あり）を正確に取得
def get_disk_info_precise():
    # df -B1 / → バイト単位で取得
    result = subprocess.check_output(["df", "-B1", "/"]).decode().split("\n")[1].split()

    used_percent = result[4].replace("%", "")     # "35%" → "35"
    free_bytes = int(result[3])                   # 例: 9345678336

    free_mb = free_bytes / (1024 * 1024)          # MBに変換（小数点あり）

    return used_percent, free_mb

# CSV 初期化
try:
    open(CSV_FILE, "r")
except FileNotFoundError:
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "timestamp",
            "cpu_temp",
            "cpu_usage",
            "memory_usage",
            "disk_usage",
            "disk_use_percent",
            "disk_free_mb"
        ])

now = datetime.now().isoformat(timespec="seconds")

# 🔥 ディスク情報を取得
disk_use_percent, disk_free_mb = get_disk_info_precise()

# CSV にシステム情報だけ保存
with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        now,
        get_cpu_temp(),
        get_cpu_usage(),
        get_memory_usage(),
        get_disk_usage(),
        disk_use_percent,
        f"{disk_free_mb:.2f}"   # 小数点2桁
    ])

# syslog_tail を別ファイルに保存
with open(SYSLOG_FILE, "a", encoding="utf-8") as f:
    f.write(f"\n--- {now} ---\n")
    f.write(get_syslog_tail())

# dmesg_tail を別ファイルに保存
with open(DMESG_FILE, "a", encoding="utf-8") as f:
    f.write(f"\n--- {now} ---\n")
    f.write(get_dmesg_tail())

print("Saved system logs.")
