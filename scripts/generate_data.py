import argparse
import os
import random

HEADER = "timestamp,service,level,status,latency_ms,bytes\n"
SERVICES = ("auth", "billing", "search", "gateway", "orders")

INFO_CODES = (200, 200, 200, 201, 204)
WARN_CODES = (400, 401, 403, 404, 429)
ERROR_CODES = (500, 502, 503, 504)

BASE_TS = 1735689600000  # 1st Jan 2025 00:00:00 UTC in ms
DAY_MS = 86_400_000 # milliseconds in a day

def make_row(rng):
    ts = BASE_TS + rng.randrange(DAY_MS)
    service = rng.choice(SERVICES)

    r = rng.randrange(100)

    if r < 75:
        level = "INFO"
        status = rng.choice(INFO_CODES)
        latency = rng.randint(5, 100)
        nbytes = rng.randint(128, 16384)
    elif r < 90:
        level = "WARN"
        status = rng.choice(WARN_CODES)
        latency = rng.randint(50, 600)
        nbytes = rng.randint(64, 4096)
    else:
        level = "ERROR"
        status = rng.choice(ERROR_CODES)
        latency = rng.randint(200, 5000)
        nbytes = rng.randint(64, 2048)

    return f"{ts},{service},{level},{status},{latency},{nbytes}\n"

