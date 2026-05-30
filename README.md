# Lauty Fetch

discord username checker / vanity sniper / user lookup tool.

run it, pick an option, let it cook.

## what it does

- **username checker** — generates random names (or brute forces all 3-letter combos) and checks if they're available on discord
- **vanity url checker** — check if discord.gg/XXXX codes are free
- **user fingerprint** — lookup any user by id, see their badges, banner, bio, connected accounts
- **sniper mode** — watch a username in loop, get notified when it drops
- **config menu** — add your discord tokens, webhooks, proxy sources without editing files

## setup

```bash
# you just need python 3 and the requests library
pip install requests

# run it
python Lauty_Fetch.py
```

## how it works

the tool grabs proxies from like 40+ public sources, tests them against discord, keeps the ones that work. each thread runs on its own proxy and rotates when it gets ratelimited.

you can also add your own proxies if you have private ones.

## webhook config

to get notifications when a username pops:

1. go to **option 5** in the menu
2. pick **manage webhooks**
3. paste your discord webhook url
4. toggle it on

you can have multiple webhooks active at once.

## tokens

if you add discord tokens in the config menu, the tool uses them for auth — better rate limits, less blocks. tokens are rotated round-robin across threads.

## notes

- results save to `usernames_disponibles.txt`
- your api keys / tokens live in `apis.json` (gitignored)
- don't be dumb with this
