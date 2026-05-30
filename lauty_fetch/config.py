"""
Configuración centralizada del proyecto.
"""
import os

# ─── Discord API ──────────────────────────────────────────────
DISCORD_URL = "https://discord.com/api/v9/unique-username/username-attempt-unauthed"
MAX_RETRIES = 4

# ─── Webhook (set via environment variable or configure via option 5) ─
WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL", "")

# ─── Colores ANSI ─────────────────────────────────────────────
CYAN   = "\033[96m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
GRAY   = "\033[90m"
RED    = "\033[91m"
RESET  = "\033[0m"
BOLD   = "\033[1m"
CLEAR_LINE = "\033[2K\033[1G"

# ─── Archivos ─────────────────────────────────────────────────
RESULTS_FILE = "usernames_disponibles.txt"

# ─── ASCII Art ────────────────────────────────────────────────
LAUTY_ART = r"""
 ██╗      █████╗ ██╗   ██╗████████╗██╗   ██╗
 ██║     ██╔══██╗██║   ██║╚══██╔══╝╚██╗ ██╔╝
 ██║     ███████║██║   ██║   ██║    ╚████╔╝ 
 ██║     ██╔══██║██║   ██║   ██║     ╚██╔╝  
 ███████╗██║  ██║╚██████╔╝   ██║      ██║   
 ╚══════╝╚═╝  ╚═╝ ╚═════╝    ╚═╝      ╚═╝   
"""

# ─── User Agents ──────────────────────────────────────────────
UA_LIST = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
]

# ─── Fuentes de proxies ───────────────────────────────────────
PROXY_SOURCES = [
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt",
    "https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt",
    "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/http.txt",
    "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/https.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies_anonymous/http.txt",
    "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-http.txt",
    "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-https.txt",
    "https://raw.githubusercontent.com/almroot/proxylist/master/list.txt",
    "https://raw.githubusercontent.com/roosterkid/openproxylist/main/HTTPS_RAW.txt",
    "https://raw.githubusercontent.com/mmpx12/proxy-list/master/http.txt",
    "https://raw.githubusercontent.com/mmpx12/proxy-list/master/https.txt",
    "https://raw.githubusercontent.com/prxchk/proxy-list/main/http.txt",
    "https://raw.githubusercontent.com/ALIILAPRO/Proxy/main/http.txt",
    "https://raw.githubusercontent.com/zevtyardt/proxy-list/main/http.txt",
    "https://raw.githubusercontent.com/zevtyardt/proxy-list/main/all.txt",
    "https://raw.githubusercontent.com/rx443/proxy-list/main/online/http.txt",
    "https://raw.githubusercontent.com/Anonym0usWork1221/Free-Proxies/main/proxy_files/http_proxies.txt",
    "https://raw.githubusercontent.com/officialputuid/KangProxy/KangProxy/http/http.txt",
    "https://raw.githubusercontent.com/ErcinDedeoglu/proxies/main/proxies/http.txt",
    "https://raw.githubusercontent.com/mertguvencli/http-proxy-list/main/proxy-list/data.txt",
    "https://raw.githubusercontent.com/proxifly/free-proxy-list/main/proxies/protocols/http/data.txt",
    "https://raw.githubusercontent.com/dpangestuw/Free-Proxy/main/http_proxies.txt",
    "https://raw.githubusercontent.com/MuRongPIG/Proxy-Master/main/http.txt",
    "https://raw.githubusercontent.com/Zaeem20/FREE_PROXIES_LIST/master/http.txt",
    "https://raw.githubusercontent.com/Zaeem20/FREE_PROXIES_LIST/master/https.txt",
    "https://raw.githubusercontent.com/sunny9577/proxy-scraper/master/proxies.txt",
    "https://raw.githubusercontent.com/elliottophellia/yakumo/master/results/http/global/http_checked.txt",
    "https://raw.githubusercontent.com/casals-ar/proxy-list/main/http",
    "https://raw.githubusercontent.com/HyperBeats/proxy-list/main/http.txt",
    "https://raw.githubusercontent.com/saisuiu/Lionkings-Http-Proxys-Lists/main/cnfree.txt",
    "https://raw.githubusercontent.com/Nocturnaled/Proxy-List/master/proxy.txt",
    "https://raw.githubusercontent.com/TuanMinPay/live-proxy/master/http.txt",
    "https://raw.githubusercontent.com/im-razvan/proxy_list/main/http.txt",
    "https://api.proxyscrape.com/v3/free-proxy-list/get?request=getproxies&protocol=http&timeout=5000&proxy_format=ipport&format=text",
    "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=5000&country=all&ssl=all&anonymity=all",
    "https://proxy-list.download/api/v1/get?type=http",
    "https://proxy-list.download/api/v1/get?type=https",
    "https://openproxylist.xyz/http.txt",
    "https://multiproxy.org/txt_all/proxy.txt",
    "https://www.proxyscan.io/download?type=http",
]

# ─── Generación de usernames ──────────────────────────────────
BF3_CHARS = "abcdefghijklmnopqrstuvwxyz0123456789._"
BF3_TOTAL = len(BF3_CHARS) ** 3  # 54,872

VOWELS     = ["a", "e", "i", "o", "u"]
CONSONANTS = ["b", "c", "d", "f", "g", "h", "j", "k", "l", "m",
              "n", "p", "r", "s", "t", "v", "w", "x", "y", "z"]

LEET_MAP = {"a": "4", "e": "3", "i": "1", "o": "0", "s": "5"}

WORD_LIST = [
    "vibe","zero","fake","love","pure","dark","fire","cold","bold","dusk",
    "neon","glow","haze","flux","void","soul","edge","core","nova","luna",
    "star","moon","echo","mist","wave","blur","fade","rust","iron","silk",
    "jade","opal","ruby","onyx","sage","lore","myth","rune","vale","dune",
    "demo","king","lord","duke","hero","wolf","bear","hawk","lion","crow",
    "apex","peak","base","zone","node","grid","link","byte","data","code",
    "doom","gore","rage","fury","riot","pain","hate","envy","lust","vice",
    "gold","cash","coin","rich","rank","fame","clue","deal","gain","loss",
    "life","dead","born","free","real","true","epic","rare","wild","raw",
    "fast","slow","high","deep","wide","long","hard","soft","cool","warm",
    "pink","blue","gray","teal","cyan","lime","aqua","rose","wine","clay",
    "club","crew","gang","team","pack","clan","band","army","unit","side",
    "spin","jump","rush","dash","push","pull","drop","rise","fall","sink",
    "hunt","seek","find","hide","trap","lock","open","shut","hold","grip",
    "play","game","test","quiz","race","duel","bout","spar","braw","fray",
    "city","town","road","path","gate","door","wall","roof","deck","yard",
    "plot","plan","idea","hack","leak","scan","flag","mark","sign","logo",
    "dust","sand","rock","wood","bark","leaf","vine","root","moss","fern",
    "acid","base","salt","lime","zinc","iron","lead","gold","rust","ash",
]
