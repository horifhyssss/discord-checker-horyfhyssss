"""
Envío de notificaciones a Discord vía webhook.
Soporta múltiples webhooks configurados en apis.json.
"""
import requests

from . import config
from . import api_config


def send_webhook(username):
    """Envía notificación a TODOS los webhooks activos configurados."""
    urls = api_config.get_active_webhooks()

    for url in urls:
        try:
            requests.post(url, json={
                "embeds": [{
                    "title": "✅ Username Available!",
                    "description": f"**`{username}`** está disponible en Discord!",
                    "color": 0x00ff99,
                    "footer": {"text": "Lauty Checker"}
                }]
            }, timeout=8)
        except Exception:
            pass
