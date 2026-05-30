"""
Verificador de Vanity URLs de Discord.
Comprueba si un código de invitación personalizado (discord.gg/XXXXX) está disponible.
"""
import requests
import random

from . import config


def make_headers():
    return {
        "User-Agent": random.choice(config.UA_LIST),
        "X-Discord-Locale": "en-US",
        "Origin": "https://discord.com",
        "Referer": "https://discord.com/channels/@me",
    }


def check_vanity(code):
    """
    Verifica si un código vanity está disponible o tomado.

    Args:
        code: Código vanity (ej: "ejemplo" de discord.gg/ejemplo)

    Returns:
        dict con:
          - available: bool (True=disponible, False=tomado, None=error)
          - guild_name: str (nombre del server si está tomado)
          - guild_info: dict (info del server si está tomado)
          - error: str (mensaje de error si ocurrió)
    """
    clean_code = code.strip().split("/")[-1].split(".")[0]
    if not clean_code:
        return {"available": None, "error": "Código vacío"}

    try:
        r = requests.get(
            f"https://discord.com/api/v9/invites/{clean_code}",
            headers=make_headers(),
            params={"with_counts": "true", "with_expiration": "true"},
            timeout=6,
        )

        if r.status_code == 200:
            data = r.json()
            guild = data.get("guild", {})
            return {
                "available": False,
                "code": clean_code,
                "guild_name": guild.get("name", "Unknown"),
                "guild_id": guild.get("id"),
                "guild_info": {
                    "name": guild.get("name"),
                    "description": guild.get("description"),
                    "member_count": data.get("approximate_member_count"),
                    "presence_count": data.get("approximate_presence_count"),
                    "icon": guild.get("icon"),
                    "features": guild.get("features", []),
                    "verification_level": guild.get("verification_level"),
                },
                "channel_name": data.get("channel", {}).get("name"),
            }

        elif r.status_code == 404:
            return {"available": True, "code": clean_code}

        elif r.status_code == 429:
            return {"available": None, "code": clean_code, "error": "Rate limited"}

        else:
            return {"available": None, "code": clean_code, "error": f"HTTP {r.status_code}"}

    except requests.exceptions.Timeout:
        return {"available": None, "code": clean_code, "error": "Timeout"}
    except requests.exceptions.ConnectionError:
        return {"available": None, "code": clean_code, "error": "Connection error"}
    except Exception as e:
        return {"available": None, "code": clean_code, "error": str(e)}


def check_multiple(codes, verbose=True):
    """
    Verifica múltiples códigos vanity.
    
    Args:
        codes: Lista de códigos a verificar
        verbose: Mostrar progreso
    
    Returns:
        (disponibles, tomados, errores)
    """
    disponibles = []
    tomados = []
    errores = []

    for i, code in enumerate(codes):
        if verbose:
            print(f"\r{config.CYAN}[{i+1}/{len(codes)}]{config.RESET} Verificando {code}...", end="", flush=True)
        
        result = check_vanity(code)
        
        if result["available"] is True:
            disponibles.append(code)
        elif result["available"] is False:
            tomados.append((code, result["guild_name"]))
        else:
            errores.append((code, result.get("error", "Unknown")))

    if verbose:
        print()
    
    return disponibles, tomados, errores
