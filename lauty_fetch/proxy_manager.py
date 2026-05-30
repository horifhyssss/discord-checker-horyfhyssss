"""
Gestión del pool de proxies: descarga desde múltiples fuentes, testeo, pool thread-safe.
"""
import random
import threading
import time

import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

from . import config
from . import api_config


# ─── Pool global ──────────────────────────────────────────────
_proxy_pool  = []
_proxy_rl    = {}   # proxy -> timestamp fin de ratelimit
_proxy_score = {}   # proxy -> requests exitosos
_proxy_lock  = threading.Lock()
_pool_ready  = threading.Event()
_reloading   = False


def _fetch_source(url):
    try:
        r = requests.get(url, timeout=9, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        if r.status_code == 200:
            out = []
            for l in r.text.splitlines():
                l = l.strip()
                if ":" in l and len(l) < 25 and l[0].isdigit():
                    out.append(l)
            return out
    except Exception:
        pass
    return []


def _test_proxy(proxy_str):
    """
    Test doble:
    1) Conectividad básica (httpbin)
    2) Llegada a Discord gateway
    Retorna True solo si AMBOS pasan.
    """
    proxies = {"http": f"http://{proxy_str}", "https": f"http://{proxy_str}"}
    try:
        r1 = requests.get("http://httpbin.org/ip", proxies=proxies, timeout=4)
        if r1.status_code != 200:
            return False
        r2 = requests.get("https://discord.com/api/v9/gateway", proxies=proxies, timeout=4)
        return r2.status_code == 200
    except Exception:
        return False


def load_proxies(verbose=True):
    global _proxy_pool, _proxy_rl, _proxy_score, _reloading
    _reloading = True

    if verbose:
        print(config.CYAN + f"[*] Descargando proxies de {len(config.PROXY_SOURCES)} fuentes en paralelo..." + config.RESET, flush=True)

    # Incluir fuentes personalizadas del usuario
    all_sources = list(config.PROXY_SOURCES)
    custom_sources = api_config.get_custom_proxy_sources()
    all_sources.extend(custom_sources)

    raw = set()
    with ThreadPoolExecutor(max_workers=len(all_sources)) as ex:
        for result in ex.map(_fetch_source, all_sources):
            raw.update(result)

    total_raw = len(raw)
    if verbose:
        print(config.CYAN + f"[*] {total_raw:,} proxies descargados. Testeando (doble verificación)..." + config.RESET, flush=True)

    alive   = []
    raw_list = list(raw)
    random.shuffle(raw_list)

    # Testear hasta 5000 en paralelo con 500 threads, parar al llegar a 400 vivos
    with ThreadPoolExecutor(max_workers=500) as ex:
        futures = {ex.submit(_test_proxy, p): p for p in raw_list[:5000]}
        for f in as_completed(futures):
            if f.result():
                alive.append(futures[f])
            if len(alive) >= 400:
                for pending in futures:
                    pending.cancel()
                break

    random.shuffle(alive)
    with _proxy_lock:
        _proxy_pool  = alive
        _proxy_rl    = {}
        _proxy_score = {p: 0 for p in alive}

    _reloading = False
    _pool_ready.set()

    if verbose:
        if alive:
            print(config.GREEN + config.BOLD + f"[✓] {len(alive)} proxies funcionales verificados con Discord!" + config.RESET, flush=True)
        else:
            print(config.YELLOW + "[!] 0 proxies vivos — usando IP directa." + config.RESET, flush=True)
    return len(alive)


def get_proxy(exclude=None):
    now     = time.time()
    exclude = exclude or set()
    with _proxy_lock:
        avail = [p for p in _proxy_pool
                 if p not in exclude and _proxy_rl.get(p, 0) < now]
    if not avail:
        return None
    # Weighted: proxies con más éxitos tienen prioridad
    weights = [max(1, _proxy_score.get(p, 0) + 1) for p in avail]
    return random.choices(avail, weights=weights, k=1)[0]


def mark_rl(p, secs):
    with _proxy_lock:
        _proxy_rl[p] = time.time() + secs


def mark_dead(p):
    with _proxy_lock:
        _proxy_rl[p] = time.time() + 86400  # 24h muerto


def mark_ok(p):
    with _proxy_lock:
        _proxy_score[p] = _proxy_score.get(p, 0) + 1


def alive_count():
    now = time.time()
    with _proxy_lock:
        return len([p for p in _proxy_pool if _proxy_rl.get(p, 0) < now])


def trigger_reload():
    global _reloading
    if not _reloading:
        _reloading = True
        threading.Thread(target=load_proxies, kwargs={"verbose": False}, daemon=True).start()
