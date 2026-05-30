"""
Gestión de configuraciones de API guardadas por el usuario.
Lee y escribe el archivo apis.json con tokens de Discord, webhooks, etc.
"""
import json
import os
import sys

from . import config
from . import ui


# ─── Rutas ────────────────────────────────────────────────────
CONFIG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "apis.json")


# ─── Estructura por defecto ───────────────────────────────────
DEFAULT_CONFIG = {
    "discord_tokens": [
        {
            "name": "Mi Token",
            "token": "",
            "activo": False,
        }
    ],
    "webhook_urls": [
        {
            "name": "My Webhook",
            "url": "",
            "activo": False,
        }
    ],
    "custom_proxy_sources": [],
}


# ══════════════════════════════════════════════════════════════
# CARGAR / GUARDAR
# ══════════════════════════════════════════════════════════════
def load_config():
    """Carga la configuración desde apis.json. Si no existe, crea una por defecto."""
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, Exception):
        return dict(DEFAULT_CONFIG)

    # Asegurar que todas las claves existan
    for key in DEFAULT_CONFIG:
        if key not in data:
            data[key] = list(DEFAULT_CONFIG[key])

    return data


def save_config(data):
    """Guarda la configuración en apis.json."""
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ══════════════════════════════════════════════════════════════
# GETTERS
# ══════════════════════════════════════════════════════════════
def get_active_tokens():
    """Retorna lista de tokens de Discord activos."""
    cfg = load_config()
    return [t["token"] for t in cfg.get("discord_tokens", []) if t.get("activo") and t.get("token")]


def get_active_webhooks():
    """Retorna lista de URLs de webhook activas."""
    cfg = load_config()
    urls = [w["url"] for w in cfg.get("webhook_urls", []) if w.get("activo") and w.get("url")]
    # Fallback: check env var
    if not urls and config.WEBHOOK_URL:
        return [config.WEBHOOK_URL]
    return urls


def get_custom_proxy_sources():
    """Retorna lista de fuentes de proxies personalizadas."""
    cfg = load_config()
    return [s["url"] for s in cfg.get("custom_proxy_sources", []) if s.get("url")]


# ══════════════════════════════════════════════════════════════
# MENÚ DE CONFIGURACIÓN
# ══════════════════════════════════════════════════════════════
def show_config_menu():
    """Muestra el menú interactivo de configuración de APIs."""
    while True:
        ui.print_banner()
        print()
        print(config.BOLD + "  ⚙️  CONFIGURACIÓN DE APIS" + config.RESET)
        print(config.CYAN + "  " + "=" * 56 + config.RESET)
        print()

        cfg = load_config()

        # ── Mostrar resumen actual ────────────────────────────
        tokens = [t for t in cfg.get("discord_tokens", []) if t.get("token")]
        webhooks = [w for w in cfg.get("webhook_urls", []) if w.get("url")]
        proxies = [s for s in cfg.get("custom_proxy_sources", []) if s.get("url")]

        print(f"  {config.CYAN}Discord Tokens:{config.RESET}       {len(tokens)} configurados  ({sum(1 for t in tokens if t.get('activo'))} activos)")
        print(f"  {config.CYAN}Webhook URLs:{config.RESET}         {len(webhooks)} configuradas ({sum(1 for w in webhooks if w.get('activo'))} activas)")
        print(f"  {config.CYAN}Fuentes Proxy Personalizadas:{config.RESET} {len(proxies)}")
        print()
        print(config.CYAN + "  " + "-" * 56 + config.RESET)
        print()
        print("  1)  " + config.CYAN + "Gestionar Discord Tokens" + config.RESET)
        print("  2)  " + config.GREEN + "Gestionar Webhook URLs" + config.RESET)
        print("  3)  " + config.YELLOW + "Gestionar Fuentes Proxy" + config.RESET)
        print()
        print("  0)  " + config.GRAY + "Volver al menú principal" + config.RESET)
        print()
        choice = input(config.CYAN + "  Selecciona (0-3): " + config.RESET).strip()

        if choice == "1":
            _manage_tokens()
        elif choice == "2":
            _manage_webhooks()
        elif choice == "3":
            _manage_proxy_sources()
        elif choice == "0":
            break
        else:
            print(config.YELLOW + "  [!] Opción inválida." + config.RESET)


def _manage_tokens():
    """Gestionar Discord tokens."""
    cfg = load_config()
    tokens = cfg.get("discord_tokens", [])

    while True:
        ui.print_banner()
        print()
        print(config.BOLD + "  🎫 DISCORD TOKENS" + config.RESET)
        print(config.CYAN + "  " + "=" * 56 + config.RESET)
        print()
        print(f"  {config.GRAY}Los tokens se usan para llamadas autenticadas a la API de Discord.{config.RESET}")
        print(f"  {config.GRAY}Con token: mejores rate limits y acceso a endpoints privados.{config.RESET}")
        print()

        if not tokens:
            print(f"  {config.YELLOW}No hay tokens configurados.{config.RESET}")
        else:
            for i, t in enumerate(tokens, 1):
                masked = t["token"][:20] + "..." if len(t["token"]) > 24 else "(vacío)"
                status = config.GREEN + "✓" + config.RESET if t.get("activo") else config.RED + "✗" + config.RESET
                print(f"  {i}. {status} {config.CYAN}{t['name']}{config.RESET} — {config.GRAY}{masked}{config.RESET}")

        print()
        print(config.CYAN + "  " + "-" * 40 + config.RESET)
        print()
        print("  a)  " + config.GREEN + "Agregar token" + config.RESET)

        if tokens:
            print("  e)  " + config.YELLOW + "Editar token" + config.RESET)
            print("  t)  " + config.CYAN + "Toggle activar/desactivar" + config.RESET)
            print("  d)  " + config.RED + "Eliminar token" + config.RESET)

        print("  0)  " + config.GRAY + "Volver" + config.RESET)
        print()
        choice = input(config.CYAN + "  Opción: " + config.RESET).strip().lower()

        if choice == "a":
            print()
            name = input(config.CYAN + "  Nombre del token: " + config.RESET).strip()
            if not name:
                continue
            token = input(config.CYAN + "  Token de Discord: " + config.RESET).strip()
            if not token:
                continue
            tokens.append({"name": name, "token": token, "activo": True})
            save_config(cfg)
            print(config.GREEN + f"  ✓ Token '{name}' agregado." + config.RESET)

        elif choice == "e" and tokens:
            try:
                idx = int(input(config.CYAN + f"  Número a editar (1-{len(tokens)}): " + config.RESET).strip()) - 1
                if 0 <= idx < len(tokens):
                    print()
                    new_name = input(config.CYAN + f"  Nuevo nombre [{tokens[idx]['name']}]: " + config.RESET).strip()
                    if new_name:
                        tokens[idx]["name"] = new_name
                    new_token = input(config.CYAN + "  Nuevo token (Enter para mantener): " + config.RESET).strip()
                    if new_token:
                        tokens[idx]["token"] = new_token
                    save_config(cfg)
                    print(config.GREEN + "  ✓ Token actualizado." + config.RESET)
            except ValueError:
                pass

        elif choice == "t" and tokens:
            try:
                idx = int(input(config.CYAN + f"  Número a togglear (1-{len(tokens)}): " + config.RESET).strip()) - 1
                if 0 <= idx < len(tokens):
                    tokens[idx]["activo"] = not tokens[idx].get("activo", False)
                    save_config(cfg)
                    status = "activado" if tokens[idx]["activo"] else "desactivado"
                    print(config.GREEN + f"  ✓ Token '{tokens[idx]['name']}' {status}." + config.RESET)
            except ValueError:
                pass

        elif choice == "d" and tokens:
            try:
                idx = int(input(config.CYAN + f"  Número a eliminar (1-{len(tokens)}): " + config.RESET).strip()) - 1
                if 0 <= idx < len(tokens):
                    removed = tokens.pop(idx)
                    save_config(cfg)
                    print(config.GREEN + f"  ✓ Token '{removed['name']}' eliminado." + config.RESET)
            except ValueError:
                pass
        elif choice == "0":
            break


def _manage_webhooks():
    """Gestionar URLs de webhook."""
    cfg = load_config()
    webhooks = cfg.get("webhook_urls", [])

    while True:
        ui.print_banner()
        print()
        print(config.BOLD + "  🔔 WEBHOOK URLS" + config.RESET)
        print(config.CYAN + "  " + "=" * 56 + config.RESET)
        print()
        print(f"  {config.GRAY}Los webhooks se usan para notificar usernames disponibles.{config.RESET}")
        print(f"  {config.GRAY}Puedes tener varios webhooks activos simultáneamente.{config.RESET}")
        print()

        if not webhooks:
            print(f"  {config.YELLOW}No hay webhooks configurados.{config.RESET}")
        else:
            for i, w in enumerate(webhooks, 1):
                url_short = w["url"][:50] + "..." if len(w["url"]) > 53 else w["url"]
                status = config.GREEN + "✓" + config.RESET if w.get("activo") else config.RED + "✗" + config.RESET
                print(f"  {i}. {status} {config.GREEN}{w['name']}{config.RESET} — {config.GRAY}{url_short}{config.RESET}")

        print()
        print(config.CYAN + "  " + "-" * 40 + config.RESET)
        print()
        print("  a)  " + config.GREEN + "Agregar webhook" + config.RESET)
        if webhooks:
            print("  e)  " + config.YELLOW + "Editar webhook" + config.RESET)
            print("  t)  " + config.CYAN + "Toggle activar/desactivar" + config.RESET)
            print("  d)  " + config.RED + "Eliminar webhook" + config.RESET)
        print("  0)  " + config.GRAY + "Volver" + config.RESET)
        print()
        choice = input(config.CYAN + "  Opción: " + config.RESET).strip().lower()

        if choice == "a":
            print()
            name = input(config.CYAN + "  Nombre del webhook: " + config.RESET).strip()
            if not name:
                continue
            url = input(config.CYAN + "  Webhook URL: " + config.RESET).strip()
            if not url:
                continue
            webhooks.append({"name": name, "url": url, "activo": True})
            cfg["webhook_urls"] = webhooks
            save_config(cfg)
            print(config.GREEN + f"  ✓ Webhook '{name}' agregado." + config.RESET)

        elif choice == "e" and webhooks:
            try:
                idx = int(input(config.CYAN + f"  Número a editar (1-{len(webhooks)}): " + config.RESET).strip()) - 1
                if 0 <= idx < len(webhooks):
                    print()
                    new_name = input(config.CYAN + f"  Nuevo nombre [{webhooks[idx]['name']}]: " + config.RESET).strip()
                    if new_name:
                        webhooks[idx]["name"] = new_name
                    new_url = input(config.CYAN + "  Nueva URL (Enter para mantener): " + config.RESET).strip()
                    if new_url:
                        webhooks[idx]["url"] = new_url
                    cfg["webhook_urls"] = webhooks
                    save_config(cfg)
                    print(config.GREEN + "  ✓ Webhook actualizado." + config.RESET)
            except ValueError:
                pass

        elif choice == "t" and webhooks:
            try:
                idx = int(input(config.CYAN + f"  Número a togglear (1-{len(webhooks)}): " + config.RESET).strip()) - 1
                if 0 <= idx < len(webhooks):
                    webhooks[idx]["activo"] = not webhooks[idx].get("activo", False)
                    cfg["webhook_urls"] = webhooks
                    save_config(cfg)
                    status = "activado" if webhooks[idx]["activo"] else "desactivado"
                    print(config.GREEN + f"  ✓ Webhook '{webhooks[idx]['name']}' {status}." + config.RESET)
            except ValueError:
                pass

        elif choice == "d" and webhooks:
            try:
                idx = int(input(config.CYAN + f"  Número a eliminar (1-{len(webhooks)}): " + config.RESET).strip()) - 1
                if 0 <= idx < len(webhooks):
                    removed = webhooks.pop(idx)
                    cfg["webhook_urls"] = webhooks
                    save_config(cfg)
                    print(config.GREEN + f"  ✓ Webhook '{removed['name']}' eliminado." + config.RESET)
            except ValueError:
                pass
        elif choice == "0":
            break


def _manage_proxy_sources():
    """Gestionar fuentes de proxies personalizadas."""
    cfg = load_config()
    sources = cfg.get("custom_proxy_sources", [])

    while True:
        ui.print_banner()
        print()
        print(config.BOLD + "  🌐 FUENTES PROXY PERSONALIZADAS" + config.RESET)
        print(config.CYAN + "  " + "=" * 56 + config.RESET)
        print()
        print(f"  {config.GRAY}Agrega URLs de listas de proxies para que el script las use.{config.RESET}")
        print(f"  {config.GRAY}Útil si tienes proxies privados o de pago.{config.RESET}")
        print()

        if not sources:
            print(f"  {config.YELLOW}No hay fuentes personalizadas.{config.RESET}")
        else:
            for i, s in enumerate(sources, 1):
                url_short = s["url"][:55] + "..." if len(s["url"]) > 58 else s["url"]
                print(f"  {i}. {config.CYAN}{s['name']}{config.RESET} — {config.GRAY}{url_short}{config.RESET}")

        print()
        print(config.CYAN + "  " + "-" * 40 + config.RESET)
        print()
        print("  a)  " + config.GREEN + "Agregar fuente" + config.RESET)
        if sources:
            print("  d)  " + config.RED + "Eliminar fuente" + config.RESET)
        print("  0)  " + config.GRAY + "Volver" + config.RESET)
        print()
        choice = input(config.CYAN + "  Opción: " + config.RESET).strip().lower()

        if choice == "a":
            print()
            name = input(config.CYAN + "  Nombre de la fuente: " + config.RESET).strip()
            if not name:
                continue
            url = input(config.CYAN + "  URL de la lista de proxies: " + config.RESET).strip()
            if not url:
                continue
            sources.append({"name": name, "url": url})
            cfg["custom_proxy_sources"] = sources
            save_config(cfg)
            print(config.GREEN + f"  ✓ Fuente '{name}' agregada." + config.RESET)

        elif choice == "d" and sources:
            try:
                idx = int(input(config.CYAN + f"  Número a eliminar (1-{len(sources)}): " + config.RESET).strip()) - 1
                if 0 <= idx < len(sources):
                    removed = sources.pop(idx)
                    cfg["custom_proxy_sources"] = sources
                    save_config(cfg)
                    print(config.GREEN + f"  ✓ Fuente '{removed['name']}' eliminada." + config.RESET)
            except ValueError:
                pass
        elif choice == "0":
            break
