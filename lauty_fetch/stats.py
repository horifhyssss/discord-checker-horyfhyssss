"""
Estadísticas globales thread-safe y logging en tiempo real.
"""
import threading
import time
import sys

from . import config

# ─── Estado global ────────────────────────────────────────────
stats = {
    "checked": 0,
    "taken": 0,
    "available": 0,
    "errors": 0,
    "rl": 0,
}
stats_lock = threading.Lock()
print_lock = threading.Lock()
found_names = []
start_time = 0


def inc(key, n=1):
    with stats_lock:
        stats[key] += n


def save_to_file(username):
    with stats_lock:
        with open(config.RESULTS_FILE, "a", encoding="utf-8") as f:
            f.write(username + "\n")


# ─── Display ──────────────────────────────────────────────────
def print_stats_line():
    from . import proxy_manager
    elapsed = time.time() - start_time if start_time else 0
    speed = stats["checked"] / elapsed if elapsed > 0 else 0
    vivos = proxy_manager.alive_count()
    with stats_lock:
        line = (
            f"{config.CYAN}[STATS]{config.RESET} "
            f"Chequeados: {config.BOLD}{stats['checked']}{config.RESET}  "
            f"Taken: {config.GRAY}{stats['taken']}{config.RESET}  "
            f"Available: {config.GREEN}{config.BOLD}{stats['available']}{config.RESET}  "
            f"RL: {config.YELLOW}{stats['rl']}{config.RESET}  "
            f"Proxies: {config.CYAN}{vivos}{config.RESET}  "
            f"Speed: {config.CYAN}{speed:.1f}/s{config.RESET}"
        )
    with print_lock:
        sys.stdout.write(f"\r{config.CLEAR_LINE}{line}")
        sys.stdout.flush()


def stats_printer_thread(stop_event):
    while not stop_event.is_set():
        print_stats_line()
        time.sleep(0.3)
    print_stats_line()
    print()


def log_available(username):
    with print_lock:
        sys.stdout.write(f"\r{config.CLEAR_LINE}")
        print(config.GREEN + config.BOLD + f"  ★ [AVAILABLE] {username}" + config.RESET, flush=True)


def log_event(color, tag, msg):
    with print_lock:
        sys.stdout.write(f"\r{config.CLEAR_LINE}")
        print(color + f"  {tag} {msg}" + config.RESET, flush=True)
