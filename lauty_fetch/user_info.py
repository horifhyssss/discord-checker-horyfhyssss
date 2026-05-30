"""
Fingerprint completo de usuario de Discord.
Obtiene perfil público: ID, username, avatar, banner, badges, bio, etc.
"""
import requests
import random

from . import config


# ─── Badges de Discord (public_flags) ─────────────────────────
BADGES = {
    1 << 0:  "🌟 Staff",
    1 << 1:  "🤝 Partner",
    1 << 2:  "🏅 HypeSquad Events",
    1 << 3:  "🐛 Bug Hunter L1",
    1 << 6:  "💪 HypeSquad Bravery",
    1 << 7:  "🧠 HypeSquad Brilliance",
    1 << 8:  "⚖️ HypeSquad Balance",
    1 << 9:  "⭐ Early Supporter",
    1 << 14: "🐞 Bug Hunter L2",
    1 << 16: "🤖 Verified Bot",
    1 << 17: "👨‍💻 Verified Dev",
    1 << 18: "🛡️ Certified Mod",
    1 << 19: "⚡ HTTP Interactions Bot",
}

PREMIUM_TYPES = {
    0: "None",
    1: "Nitro Classic",
    2: "Nitro",
    3: "Nitro Basic",
}


def make_headers():
    return {
        "User-Agent": random.choice(config.UA_LIST),
        "X-Discord-Locale": "en-US",
        "Origin": "https://discord.com",
        "Referer": "https://discord.com/channels/@me",
    }


def parse_badges(public_flags):
    """Convierte public_flags (int) en lista de badges legibles."""
    if not public_flags:
        return []
    return [name for bit, name in BADGES.items() if public_flags & bit]


def avatar_url(user_id, avatar_hash, size=256):
    """Construye URL del avatar."""
    if not avatar_hash:
        return None
    ext = "gif" if avatar_hash.startswith("a_") else "png"
    return f"https://cdn.discordapp.com/avatars/{user_id}/{avatar_hash}.{ext}?size={size}"


def banner_url(user_id, banner_hash, size=480):
    """Construye URL del banner."""
    if not banner_hash:
        return None
    ext = "gif" if banner_hash.startswith("a_") else "png"
    return f"https://cdn.discordapp.com/banners/{user_id}/{banner_hash}.{ext}?size={size}"


def format_accent_color(accent_color):
    """Convierte int de color a HEX."""
    if accent_color is None:
        return None
    return f"#{accent_color:06X}"


def get_user_fingerprint(user_id):
    """
    Obtiene el perfil público completo de un usuario de Discord.

    Args:
        user_id: ID del usuario (snowflake)

    Returns:
        dict con toda la información disponible del perfil, o None si error.
    """
    headers = make_headers()
    result = {"user_id": user_id, "error": None}

    try:
        # ── Endpoint público básico ───────────────────────────
        r1 = requests.get(
            f"https://discord.com/api/v9/users/{user_id}",
            headers=headers,
            timeout=5,
        )

        if r1.status_code == 200:
            data = r1.json()
            result["username"] = data.get("username")
            result["global_name"] = data.get("global_name")
            result["discriminator"] = data.get("discriminator")
            result["display_name"] = data.get("global_name") or data.get("username")
            result["avatar_hash"] = data.get("avatar")
            result["avatar_url"] = avatar_url(user_id, data.get("avatar"))
            result["banner_hash"] = data.get("banner")
            result["banner_url"] = banner_url(user_id, data.get("banner"))
            result["accent_color"] = format_accent_color(data.get("accent_color"))
            result["public_flags"] = data.get("public_flags", 0)
            result["badges"] = parse_badges(data.get("public_flags", 0))
            result["premium_type"] = data.get("premium_type", 0)
            result["premium_name"] = PREMIUM_TYPES.get(data.get("premium_type", 0), "Unknown")
            result["bot"] = data.get("bot", False)
            result["system"] = data.get("system", False)
            result["avatar_decoration"] = data.get("avatar_decoration_data")
            result["collectibles"] = data.get("collectibles")
            result["primary_guild"] = data.get("primary_guild")
        elif r1.status_code == 404:
            result["error"] = "Usuario no encontrado"
            return result
        else:
            result["error"] = f"HTTP {r1.status_code} en GET /users/{user_id}"
            return result

        # ── Endpoint de perfil extendido (bio, etc.) ──────────
        try:
            r2 = requests.get(
                f"https://discord.com/api/v9/users/{user_id}/profile",
                headers=headers,
                timeout=5,
            )
            if r2.status_code == 200:
                profile = r2.json()
                result["bio"] = profile.get("bio")
                result["pronouns"] = profile.get("pronouns", profile.get("user_profile", {}).get("pronouns"))
                # Conexiones públicas
                connected = profile.get("connected_accounts", [])
                result["connections"] = [
                    {
                        "type": c.get("type"),
                        "name": c.get("name"),
                        "verified": c.get("verified", False),
                    }
                    for c in connected
                ] if connected else []
                # Badge adicional del perfil
                result["profile_badge"] = profile.get("badge")
            elif r2.status_code == 404:
                result["bio"] = None
                result["connections"] = []
        except Exception:
            result["bio"] = None
            result["connections"] = []

        return result

    except requests.exceptions.Timeout:
        result["error"] = "Timeout"
        return result
    except requests.exceptions.ConnectionError:
        result["error"] = "Connection error"
        return result
    except Exception as e:
        result["error"] = str(e)
        return result


def format_user_report(data):
    """
    Formatea la info del usuario en un string legible con colores.
    """
    if data.get("error"):
        return f"{config.RED}Error: {data['error']}{config.RESET}"

    lines = []
    lines.append(f"{config.CYAN}{'═' * 60}{config.RESET}")
    lines.append(f"{config.BOLD}👤 {data.get('display_name', 'Unknown')}{config.RESET}")

    # ID + Tag
    tag = f"{data['username']}#{data['discriminator']}" if data.get('discriminator') and data['discriminator'] != '0' else data.get('username', '?')
    lines.append(f"  {config.GRAY}ID:{config.RESET} {data['user_id']}")
    lines.append(f"  {config.GRAY}Tag:{config.RESET} {tag}")
    if data.get("global_name"):
        lines.append(f"  {config.GRAY}Global Name:{config.RESET} {data['global_name']}")

    # Badges
    if data.get("badges"):
        lines.append(f"  {config.GRAY}Badges:{config.RESET} {'  '.join(data['badges'])}")

    # Premium
    if data.get("premium_type", 0) > 0:
        lines.append(f"  {config.GRAY}Nitro:{config.RESET} {data['premium_name']}")

    # Bot
    if data.get("bot"):
        lines.append(f"  {config.GRAY}Type:{config.RESET} 🤖 Bot")

    # Avatar
    if data.get("avatar_url"):
        lines.append(f"  {config.GRAY}Avatar:{config.RESET} {data['avatar_url']}")

    # Banner
    if data.get("banner_url"):
        lines.append(f"  {config.GRAY}Banner:{config.RESET} {data['banner_url']}")
    elif data.get("accent_color"):
        lines.append(f"  {config.GRAY}Accent:{config.RESET} {data['accent_color']}")

    # Bio
    if data.get("bio"):
        bio = data["bio"][:200]
        lines.append(f"  {config.GRAY}Bio:{config.RESET} {bio}")

    # Conexiones
    if data.get("connections"):
        conns = ", ".join(
            f"{c['type']}({c['name']})" + ("✓" if c.get("verified") else "")
            for c in data["connections"]
        )
        if conns:
            lines.append(f"  {config.GRAY}Connected:{config.RESET} {conns}")

    lines.append(f"{config.CYAN}{'═' * 60}{config.RESET}")
    return "\n".join(lines)
