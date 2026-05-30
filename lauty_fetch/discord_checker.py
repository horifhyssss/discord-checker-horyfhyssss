"""
Verificación de usernames contra la API de Discord.
Manejo de sesiones thread-local, proxies, rate limits, retry y tokens.
"""
import threading
import time
import random

import requests

from . import config
from . import proxy_manager
from . import stats
from . import api_config


# ─── Tokens de Discord ────────────────────────────────────────
_tokens = []
_token_index = 0
_token_lock = threading.Lock()


def _load_tokens():
    """Carga los tokens activos desde api_config."""
    global _tokens
    _tokens = api_config.get_active_tokens()


def _get_next_token():
    """Obtiene el siguiente token round-robin."""
    global _token_index
    if not _tokens:
        return None
    with _token_lock:
        t = _tokens[_token_index % len(_tokens)]
        _token_index += 1
        return t


# Cargar tokens al importar el módulo
_load_tokens()


# ─── Sesiones thread-local ────────────────────────────────────
_thread_local = threading.local()


def make_headers(token=None):
    headers = {
        "Content-Type":     "application/json",
        "User-Agent":       random.choice(config.UA_LIST),
        "X-Discord-Locale": "en-US",
        "Origin":           "https://discord.com",
        "Referer":          "https://discord.com/register",
    }
    if token:
        headers["Authorization"] = token
    return headers


def get_session():
    if not hasattr(_thread_local, "session") or not hasattr(_thread_local, "proxy"):
        _assign_new_proxy()
    return _thread_local.session


def _assign_new_proxy():
    exclude = {getattr(_thread_local, "proxy", None)} if hasattr(_thread_local, "proxy") else set()
    proxy = proxy_manager.get_proxy(exclude=exclude)
    s = requests.Session()
    if proxy:
        url = f"http://{proxy}"
        s.proxies = {"http": url, "https": url}
    # Asignar token round-robin si hay tokens disponibles
    token = _get_next_token()
    s.headers.update(make_headers(token=token))
    _thread_local.session = s
    _thread_local.proxy   = proxy
    _thread_local.token   = token


def reset_session():
    """Cierra sesión actual y asigna proxy nuevo (proxy muerto)."""
    if hasattr(_thread_local, "session"):
        try:
            _thread_local.session.close()
        except Exception:
            pass
    _assign_new_proxy()


def rotate_session():
    """
    Asigna un proxy diferente SIN cerrar la sesión HTTP actual.
    Se usa cuando el proxy actual está rate-limited pero no muerto.
    """
    exclude = {getattr(_thread_local, "proxy", None)} if hasattr(_thread_local, "proxy") else set()
    proxy = proxy_manager.get_proxy(exclude=exclude)
    if hasattr(_thread_local, "session"):
        s = _thread_local.session
        if proxy:
            s.proxies = {"http": f"http://{proxy}", "https": f"http://{proxy}"}
        else:
            s.proxies = {}
        token = _get_next_token()
        s.headers.update(make_headers(token=token))
    _thread_local.proxy = proxy
    _thread_local.token = token if hasattr(_thread_local, "session") else None


# ══════════════════════════════════════════════════════════════
# CHECK USERNAME
# ══════════════════════════════════════════════════════════════
def check_username(username):
    payload    = {"username": username}
    fail_count = 0
    tried      = set()

    for attempt in range(config.MAX_RETRIES):
        if fail_count >= config.MAX_RETRIES:
            return "error"

        # Recargar proxies si quedan pocos
        if proxy_manager.alive_count() < 10:
            proxy_manager.trigger_reload()

        session    = get_session()
        cur_proxy  = getattr(_thread_local, "proxy", None)
        if cur_proxy:
            tried.add(cur_proxy)

        try:
            # Usar headers con token actual si está disponible
            cur_token = getattr(_thread_local, "token", None)
            r = session.post(
                config.DISCORD_URL,
                json=payload,
                headers=make_headers(token=cur_token),
                timeout=4,
            )

            if r.status_code == 200:
                taken = r.json().get("taken", True)
                if cur_proxy:
                    proxy_manager.mark_ok(cur_proxy)
                return "available" if not taken else "taken"

            elif r.status_code == 429:
                stats.inc("rl")
                if cur_proxy:
                    retry = 30.0
                    try:
                        retry = float(r.json().get("retry_after", 30))
                    except Exception:
                        pass
                    proxy_manager.mark_rl(cur_proxy, retry)
                    rotate_session()  # nuevo proxy, no mata el actual
                else:
                    time.sleep(3)
                    rotate_session()
                fail_count += 1
                continue

            elif r.status_code in (400, 401, 403):
                if cur_proxy:
                    proxy_manager.mark_ok(cur_proxy)
                return "taken"

            else:
                if cur_proxy:
                    proxy_manager.mark_dead(cur_proxy)
                reset_session()
                fail_count += 1
                continue

        except requests.exceptions.ProxyError:
            if cur_proxy:
                proxy_manager.mark_dead(cur_proxy)
            reset_session()
            fail_count += 1
            continue
        except Exception:
            if cur_proxy:
                proxy_manager.mark_dead(cur_proxy)
            reset_session()
            fail_count += 1
            continue

    # Último recurso: directo sin proxy
    try:
        r = requests.post(config.DISCORD_URL, json=payload, headers=make_headers(), timeout=5)
        if r.status_code == 200:
            taken = r.json().get("taken", True)
            return "available" if not taken else "taken"
        elif r.status_code in (400, 401, 403):
            return "taken"
        elif r.status_code == 429:
            time.sleep(3)
            return "ratelimit"
    except Exception:
        pass
    return "error"
