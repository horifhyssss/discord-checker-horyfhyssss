"""
Sniper de usernames de Discord.
Monitorea un username específico en bucle y notifica cuando se libera.
"""
import threading
import time
import sys

from . import config
from . import discord_checker as checker
from . import webhook
from . import stats


def snipe_username(username, interval=4.0, max_attempts=None):
    """
    Monitorea un username en bucle hasta que esté disponible o se detenga.

    Args:
        username: Username a monitorear
        interval: Segundos entre cada chequeo
        max_attempts: Máximo de intentos (None = infinito)

    Yields:
        dict con resultado de cada chequeo:
          - attempt: número de intento
          - status: "taken" | "available" | "error"
          - elapsed: tiempo transcurrido
    """
    start = time.time()
    attempt = 0

    while True:
        attempt += 1
        elapsed = time.time() - start

        status = checker.check_username(username)
        yield {
            "attempt": attempt,
            "status": status,
            "elapsed": elapsed,
            "username": username,
        }

        if status == "available":
            return

        if max_attempts and attempt >= max_attempts:
            return

        time.sleep(interval)


def run_sniper(username, interval=4.0, max_attempts=None):
    """
    Ejecuta el sniper con UI en tiempo real.

    Args:
        username: Username a snipear
        interval: Segundos entre chequeos
        max_attempts: Máximo de intentos (None = infinito)
    """
    print()
    print(config.BOLD + f"  🔫 Sniping: {config.CYAN}{username}{config.RESET}")
    print(f"  {config.GRAY}Intervalo: {interval}s  |  Ctrl+C para detener{config.RESET}")
    print(config.CYAN + "=" * 60 + config.RESET)
    print()

    start = time.time()
    attempt = 0
    last_line_len = 0

    try:
        for result in snipe_username(username, interval, max_attempts):
            attempt = result["attempt"]
            elapsed = result["elapsed"]

            # Limpiar línea anterior
            sys.stdout.write("\r" + " " * last_line_len + "\r")

            if result["status"] == "taken":
                line = (
                    f"  [{result['attempt']}] {config.RED}●{config.RESET} "
                    f"{config.YELLOW}{username}{config.RESET} "
                    f"{config.GRAY}— Tomado  ({elapsed:.1f}s){config.RESET}"
                )
            elif result["status"] == "available":
                line = (
                    f"  [{result['attempt']}] {config.GREEN}●{config.RESET} "
                    f"{config.GREEN}{config.BOLD}{username}{config.RESET} "
                    f"{config.GREEN}— ✅ DISPONIBLE!  ({elapsed:.1f}s){config.RESET}"
                )
                sys.stdout.write("\r" + line)
                sys.stdout.flush()
                print()

                # Notificar
                stats.log_available(username)
                webhook.send_webhook(username)

                # Resumen final
                elapsed_total = time.time() - start
                print()
                print(config.GREEN + config.BOLD + f"  🎯 ¡Username sniped en {elapsed_total:.1f}s!" + config.RESET)
                print(config.GREEN + f"  {username} está disponible!" + config.RESET)
                return
            else:
                line = (
                    f"  [{result['attempt']}] {config.RED}✗{config.RESET} "
                    f"{config.YELLOW}{username}{config.RESET} "
                    f"{config.GRAY}— Error  ({elapsed:.1f}s){config.RESET}"
                )

            last_line_len = len(line)
            sys.stdout.write("\r" + line)
            sys.stdout.flush()

    except KeyboardInterrupt:
        print()
        elapsed_total = time.time() - start
        print()
        print(config.YELLOW + f"\n  [!] Sniper detenido después de {attempt} intentos ({elapsed_total:.1f}s)." + config.RESET)
        return
