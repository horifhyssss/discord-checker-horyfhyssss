"""
Interfaz de usuario: banner, limpieza de pantalla.
"""
import os

from . import config


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    clear()
    print(config.CYAN + config.LAUTY_ART + config.RESET)
    print(config.CYAN + "=" * 60 + config.RESET)
    print(config.BOLD + "      Discord Username Checker  |  by lauty" + config.RESET)
    print(config.CYAN + "=" * 60 + config.RESET)
