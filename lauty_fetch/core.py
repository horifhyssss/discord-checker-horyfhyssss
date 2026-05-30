"""
Orquestación principal: menú interactivo con selector de herramienta, workers, resumen.
"""
import os
import subprocess
import sys
import threading
import time
import string
from queue import Queue, Empty
from concurrent.futures import ThreadPoolExecutor

from . import config
from . import proxy_manager
from . import stats
from . import ui
from . import webhook
from . import username_generator as gen
from . import discord_checker as checker
from . import vanity_checker
from . import user_info
from . import sniper
from . import api_config


# ══════════════════════════════════════════════════════════════
# MENÚ PRINCIPAL
# ══════════════════════════════════════════════════════════════
def show_main_menu():
    ui.print_banner()
    print()
    print(config.BOLD + "  🛠️  LAUTY FETCH — Tool Selector" + config.RESET)
    print(config.CYAN + "  " + "=" * 56 + config.RESET)
    print()
    print("  1)  " + config.CYAN + "Username Checker" + config.RESET + "     — Verificar disponibilidad de nombres")
    print("  2)  " + config.GREEN + "Vanity URL Checker" + config.RESET + "   — Buscar códigos vanity libres (discord.gg/XXXX)")
    print("  3)  " + config.YELLOW + "User Fingerprint" + config.RESET + "      — Perfil completo de un usuario (badges, bio, banner)")
    print("  4)  " + config.RED + "Sniper Mode" + config.RESET + "           — Monitorear un username 24/7 hasta que se libere")
    print("  5)  " + config.GREEN + "Configurar APIs" + config.RESET + "       — Gestionar tokens, webhooks y proxies")
    print()
    print("  0)  " + config.GRAY + "Salir" + config.RESET)
    print()
    choice = input(config.CYAN + "  Select (0-5): " + config.RESET).strip()
    return choice


# ══════════════════════════════════════════════════════════════
# VANITY URL CHECKER
# ══════════════════════════════════════════════════════════════
def run_vanity_checker():
    ui.print_banner()
    print()
    print(config.BOLD + "  🌐 Vanity URL Checker" + config.RESET)
    print(config.CYAN + "  " + "=" * 56 + config.RESET)
    print()
    print(f"  {config.GRAY}Ej: escribe 'lol' para verificar discord.gg/lol{config.RESET}")
    print(f"  {config.GRAY}Puedes poner varios separados por espacios{config.RESET}")
    print()
    codes_input = input(config.CYAN + "  Vanity codes: " + config.RESET).strip()

    if not codes_input:
        print(config.YELLOW + "  [!] No ingresaste códigos." + config.RESET)
        return

    codes = codes_input.replace(",", " ").split()
    codes = [c.strip() for c in codes if c.strip()]

    print()
    print(config.CYAN + f"  Verificando {len(codes)} código(s)...{config.RESET}")
    print()

    disponibles, tomados, errores = vanity_checker.check_multiple(codes)

    print()
    print(config.CYAN + "═" * 60 + config.RESET)

    if disponibles:
        print(config.GREEN + config.BOLD + f"  ✅ Disponibles ({len(disponibles)}):" + config.RESET)
        for code in disponibles:
            print(config.GREEN + f"     discord.gg/{code}" + config.RESET)

    if tomados:
        print()
        print(config.RED + f"  ❌ Tomados ({len(tomados)}):" + config.RESET)
        for code, guild in tomados:
            print(config.RED + f"     discord.gg/{code}" + config.GRAY + f"  — {guild}" + config.RESET)

    if errores:
        print()
        print(config.YELLOW + f"  ⚠️  Errores ({len(errores)}):" + config.RESET)
        for code, err in errores:
            print(config.YELLOW + f"     {code}" + config.GRAY + f"  — {err}" + config.RESET)

    print(config.CYAN + "═" * 60 + config.RESET)
    input(config.GRAY + "\n  Presiona Enter para volver al menú..." + config.RESET)


# ══════════════════════════════════════════════════════════════
# USER FINGERPRINT
# ══════════════════════════════════════════════════════════════
def run_user_fingerprint():
    ui.print_banner()
    print()
    print(config.BOLD + "  👤 User Fingerprint" + config.RESET)
    print(config.CYAN + "  " + "=" * 56 + config.RESET)
    print()
    print(f"  {config.GRAY}Ingresa un User ID de Discord (snowflake){config.RESET}")
    print(f"  {config.GRAY}Ej: 80351110224678912{config.RESET}")
    print()
    user_id = input(config.CYAN + "  User ID: " + config.RESET).strip()

    if not user_id or not user_id.isdigit():
        print(config.YELLOW + "  [!] ID inválido. Debe ser numérico." + config.RESET)
        input(config.GRAY + "\n  Presiona Enter para volver..." + config.RESET)
        return

    print()
    print(config.CYAN + f"  Obteniendo perfil de {user_id}...{config.RESET}")
    print()

    data = user_info.get_user_fingerprint(user_id)

    print()
    print(user_info.format_user_report(data))
    print()

    if data.get("avatar_url"):
        print(f"  {config.GRAY}📷 Avatar directo:{config.RESET}")
        print(f"     {data['avatar_url']}")
    if data.get("banner_url"):
        print(f"  {config.GRAY}🎨 Banner directo:{config.RESET}")
        print(f"     {data['banner_url']}")

    print()
    input(config.GRAY + "  Presiona Enter para volver al menú..." + config.RESET)


# ══════════════════════════════════════════════════════════════
# SNIPER MODE
# ══════════════════════════════════════════════════════════════
def run_sniper():
    ui.print_banner()
    print()
    print(config.BOLD + "  🔫 Sniper Mode" + config.RESET)
    print(config.CYAN + "  " + "=" * 56 + config.RESET)
    print()
    print(f"  {config.GRAY}Monitorea un username en bucle y te avisa cuando se libera.{config.RESET}")
    print()
    username = input(config.CYAN + "  Username a snipear: " + config.RESET).strip().lower()

    if not username or len(username) < 2:
        print(config.YELLOW + "  [!] Username inválido (mín 2 caracteres)." + config.RESET)
        input(config.GRAY + "\n  Presiona Enter para volver..." + config.RESET)
        return

    print()
    interval_input = input(config.CYAN + f"  Intervalo entre chequeos en segundos [4]: " + config.RESET).strip()
    try:
        interval = float(interval_input) if interval_input else 4.0
        interval = max(0.5, min(interval, 60))
    except ValueError:
        interval = 4.0

    sniper.run_sniper(username, interval)

    print()
    input(config.GRAY + "  Presiona Enter para volver al menú..." + config.RESET)


# ══════════════════════════════════════════════════════════════
# USERNAME CHECKER (existente)
# ══════════════════════════════════════════════════════════════
def worker(name_queue, stop_event):
    while not stop_event.is_set():
        try:
            username = name_queue.get(timeout=1)
        except Empty:
            break

        status = checker.check_username(username)

        if status == "available":
            stats.inc("available")
            stats.inc("checked")
            stats.found_names.append(username)
            stats.log_available(username)
            stats.save_to_file(username)
            webhook.send_webhook(username)
        elif status == "taken":
            stats.inc("taken")
            stats.inc("checked")
        elif status == "error":
            stats.inc("errors")
            stats.inc("checked")

        name_queue.task_done()


def run_username_checker():
    ui.print_banner()
    print()

    n = proxy_manager.load_proxies(verbose=True)
    print()

    # ── Modo ──────────────────────────────────────────────────
    print(config.BOLD + "Choose character mode:" + config.RESET)
    print("1) Letters only       — 4L random        (ej: x8q2)")
    print("2) Letters + numbers  — 4L random        (ej: k7b3)")
    print("3) Pronounceable      — 4L con sentido   (ej: koda, mira, aliz)")
    print("4) Leet Speak         — palabras + leet  (ej: d3mo, v1be, z3r0)")
    print("5) Brute Force 3L     — TODAS las 3L     (a-z + 0-9 + . _ )")
    mode_input = input(config.CYAN + "Select (1/2/3/4/5): " + config.RESET).strip()
    mode = int(mode_input) if mode_input in ("1", "2", "3", "4", "5") else 1

    # ── Longitud ──────────────────────────────────────────────
    if mode == 5:
        length = 3
    elif mode == 4:
        length = 4
    elif mode == 3:
        print()
        print(config.BOLD + "Choose name length for pronounceable:" + config.RESET)
        length_input = input(config.CYAN + "Enter length (3 or 4): " + config.RESET).strip()
        try:
            length = int(length_input)
            if length not in (3, 4):
                raise ValueError
        except ValueError:
            print(config.YELLOW + "Inválido. Usando 4." + config.RESET)
            length = 4
    else:
        print()
        print(config.BOLD + "Choose name length:" + config.RESET)
        length_input = input(config.CYAN + "Enter length (3 or 4): " + config.RESET).strip()
        try:
            length = int(length_input)
            if length not in (3, 4):
                raise ValueError
        except ValueError:
            print(config.YELLOW + "Inválido. Usando 4." + config.RESET)
            length = 4

    # ── Threads ───────────────────────────────────────────────
    print()
    if mode == 5:
        default_threads = 150
        rec_note = "Brute Force 3L — máximo rendimiento Ryzen 5 8600G"
    elif mode == 4:
        default_threads = 80
        rec_note = "Modo masivo base.txt"
    else:
        default_threads = 50
        rec_note = "Proxies gratis — mejor ratio disponible/bloqueado"

    print(config.BOLD + "Choose threads (10-150):" + config.RESET)
    print(f"  Recomendado: {default_threads}  ({rec_note})")
    print("  Tu PC (Ryzen 5 8600G 32GB) aguanta hasta 200 con proxies gratis")
    try:
        threads = int(input(config.CYAN + f"Threads [{default_threads}]: " + config.RESET).strip() or str(default_threads))
        threads = max(1, min(threads, 200))
    except ValueError:
        threads = default_threads
        print(config.YELLOW + f"Inválido. Usando {default_threads}." + config.RESET)

    # ── Calcular total y label ────────────────────────────────
    if mode == 5:
        total_posible = config.BF3_TOTAL
        mode_label = f"Brute Force 3L [a-z + 0-9 + ._  —  {config.BF3_TOTAL:,} combos]"
    elif mode == 4:
        _leet_variants, _from_file, total_posible = gen.generate_leet_names()
        _leet_source = "base.txt" if _from_file else "lista interna"
        mode_label = f"Leet Speak [{_leet_source} — {total_posible:,} variantes]"
    elif mode == 3:
        if length == 4:
            total_posible = (20*5*20*5) + (5*20*5*20) + (20*5*5*20) + (5*20*20*5)
        else:
            total_posible = (20*5*20) + (5*20*5)
        mode_label = f"Pronunciable ({'3L' if length==3 else '4L'} CVCV/VCVC)"
    else:
        chars = string.ascii_lowercase + (string.digits if mode == 2 else "")
        total_posible = len(chars) ** length
        mode_label = "Letras+Nums" if mode == 2 else "Solo letras"

    print()
    print(config.CYAN + f"[*] Preparando generador — {total_posible:,} combos posibles..." + config.RESET, flush=True)

    name_queue = Queue(maxsize=threads * 10)
    stop_event = threading.Event()

    # ── Hilo productor ────────────────────────────────────────
    def producer():
        if mode == 5:
            for name in gen.generate_brute3():
                if stop_event.is_set():
                    break
                name_queue.put(name)
            return
        elif mode == 4:
            for name in _leet_variants:
                if stop_event.is_set():
                    break
                name_queue.put(name)
            return
        elif mode == 3:
            g = gen.generate_pronounceable(length)
        else:
            g = gen.generate_random_names(length, mode)
        for name in g:
            if stop_event.is_set():
                break
            name_queue.put(name)

    prod_thread = threading.Thread(target=producer, daemon=True)
    prod_thread.start()

    # ── Banner de inicio ──────────────────────────────────────
    ui.print_banner()
    print(config.CYAN + f"  Modo: {mode_label} | "
                        f"Largo: {length} | "
                        f"Combos: {total_posible:,} | "
                        f"Threads: {threads}" + config.RESET)
    print(config.CYAN + "=" * 60 + config.RESET)
    print()

    # ── Stats printer ─────────────────────────────────────────
    stats.start_time = time.time()
    stats_stop = threading.Event()
    stats_thread = threading.Thread(
        target=stats.stats_printer_thread,
        args=(stats_stop,),
        daemon=True
    )
    stats_thread.start()

    # ── Workers ───────────────────────────────────────────────
    try:
        with ThreadPoolExecutor(max_workers=threads) as executor:
            futures = [
                executor.submit(worker, name_queue, stop_event)
                for _ in range(threads)
            ]
            prod_thread.join()
            name_queue.join()
            stop_event.set()
    except KeyboardInterrupt:
        print()
        print(config.YELLOW + "\n[!] Detenido por el usuario." + config.RESET)
        stop_event.set()
    finally:
        stats_stop.set()
        stats_thread.join()

    # ── Resumen final ─────────────────────────────────────────
    elapsed = time.time() - stats.start_time
    print()
    print(config.CYAN + "=" * 60 + config.RESET)
    print(config.BOLD + f"  Chequeados : {stats.stats['checked']:,}" + config.RESET)
    print(config.GREEN + config.BOLD + f"  Disponibles: {stats.stats['available']}" + config.RESET)
    print(config.GRAY  + f"  Taken      : {stats.stats['taken']:,}" + config.RESET)
    print(config.YELLOW + f"  Ratelimits : {stats.stats['rl']}" + config.RESET)
    print(config.RED   + f"  Errores    : {stats.stats['errors']}" + config.RESET)
    print(config.CYAN  + f"  Tiempo     : {elapsed:.1f}s  |  Velocidad media: {stats.stats['checked']/elapsed:.1f} checks/s" + config.RESET)

    if stats.found_names:
        print()
        print(config.GREEN + config.BOLD + "  Usernames encontrados:" + config.RESET)
        for name in stats.found_names:
            print(config.GREEN + f"    ★ {name}" + config.RESET)
        print()
        print(config.GREEN + f"  Guardados en: {config.RESULTS_FILE}" + config.RESET)
        try:
            if os.name == "nt":
                subprocess.Popen(["notepad.exe", config.RESULTS_FILE])
            elif os.name == "posix":
                for app in ("xdg-open", "gedit", "nano", "open"):
                    try:
                        subprocess.Popen([app, config.RESULTS_FILE])
                        break
                    except FileNotFoundError:
                        continue
        except Exception:
            pass
    else:
        print(config.YELLOW + "  No se encontraron usernames disponibles." + config.RESET)
    print(config.CYAN + "=" * 60 + config.RESET)


# ══════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════
def main():
    while True:
        choice = show_main_menu()

        if choice == "1":
            run_username_checker()
        elif choice == "2":
            run_vanity_checker()
        elif choice == "3":
            run_user_fingerprint()
        elif choice == "4":
            run_sniper()
        elif choice == "5":
            api_config.show_config_menu()
        elif choice == "0":
            print()
            print(config.GREEN + "  ¡Hasta luego!" + config.RESET)
            break
        else:
            print(config.YELLOW + "\n  [!] Opción inválida." + config.RESET)
            time.sleep(1)
            continue

        # Resetear estadísticas entre ejecuciones
        stats.stats = {"checked": 0, "taken": 0, "available": 0, "errors": 0, "rl": 0}
        stats.found_names = []
