"""
Generadores de usernames: aleatorio, pronunciable, leet speak, brute force 3L.
"""
import random
import string
import os
from itertools import combinations

from . import config


# ══════════════════════════════════════════════════════════════
# ALEATORIO
# ══════════════════════════════════════════════════════════════
def generate_random_names(length, mode):
    chars = string.ascii_lowercase
    if mode == 2:
        chars += string.digits
    total = len(chars) ** length
    seen = set()
    while len(seen) < total:
        name = "".join(random.choices(chars, k=length))
        if name not in seen:
            seen.add(name)
            yield name


# ══════════════════════════════════════════════════════════════
# BRUTE FORCE 3L
# ══════════════════════════════════════════════════════════════
def generate_brute3():
    seen = set()
    while len(seen) < config.BF3_TOTAL:
        name = "".join(random.choices(config.BF3_CHARS, k=3))
        if name not in seen:
            seen.add(name)
            yield name


# ══════════════════════════════════════════════════════════════
# PRONUNCIABLE
# ══════════════════════════════════════════════════════════════
def _pronounceable_patterns(length):
    V, C = config.VOWELS, config.CONSONANTS
    if length == 4:
        return [
            [C, V, C, V],   # koda, mira, luty
            [V, C, V, C],   # aliz, erun, omax
            [C, V, V, C],   # kaul, bees, tour
            [V, C, C, V],   # orba, ulna, inka
        ]
    else:
        return [
            [C, V, C],      # kat, run, mix
            [V, C, V],      # iru, ola, eka
        ]


def generate_pronounceable(length):
    patterns = _pronounceable_patterns(length)
    if length == 4:
        total = (20*5*20*5) + (5*20*5*20) + (20*5*5*20) + (5*20*20*5)
    else:
        total = (20*5*20) + (5*20*5)
    seen = set()
    while len(seen) < total:
        pattern = random.choice(patterns)
        name = "".join(random.choice(pool) for pool in pattern)
        if name not in seen:
            seen.add(name)
            yield name


# ══════════════════════════════════════════════════════════════
# LEET SPEAK
# ══════════════════════════════════════════════════════════════
def _load_word_source():
    BASE_FILE = "base.txt"
    if os.path.exists(BASE_FILE):
        def _file_gen():
            with open(BASE_FILE, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    word = line.strip().lower()
                    if len(word) == 4 and word.isalpha():
                        yield word
        return _file_gen(), True
    else:
        return (w for w in config.WORD_LIST if len(w) == 4), False


def generate_leet_names():
    word_source, from_file = _load_word_source()
    seen = set()
    variants = []

    for word in word_source:
        positions = [(i, ch) for i, ch in enumerate(word) if ch in config.LEET_MAP]
        if not positions:
            continue
        for r in range(1, min(3, len(positions) + 1)):
            for combo in combinations(positions, r):
                variant = list(word)
                for idx, ch in combo:
                    variant[idx] = config.LEET_MAP[ch]
                result = "".join(variant)
                if result not in seen and any(c.isdigit() for c in result):
                    seen.add(result)
                    variants.append(result)

    random.shuffle(variants)
    return variants, from_file, len(variants)
