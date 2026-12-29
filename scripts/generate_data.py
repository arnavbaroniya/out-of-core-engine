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

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required = True)
    parser.add_argument("--seed", type = int, default = 42)
    parser.add_argument("--rows", type = int)
    parser.add_argument("--target-mb", type = float)

    args = parser.parse_args()

    if (args.rows is None) == (args.target_mb is None):
        parser.error("pass either --rows or --target-mb (not both)")
    if args.rows is not None and args.rows < 0:
        parser.error("--rows can't be negative")
    if args.target_mb is not None and args.target_mb <= 0:
        parser.error("--target-mb has to be positive")

    out_dir = os.path.dirname(args.output)
    if out_dir:
        os.makedirs(out_dir, exist_ok = True)

    rng = random.Random(args.seed)
    if args.target_mb is not None:
        target_bytes = int(args.target_mb * 1024 * 1024)
    else:
        target_bytes = None

    wrows = 0
    wbytes = len(HEADER)

    buf = []

    with open(args.output, "w", encoding="ascii", newline="\n", buffering=4 * 1024 * 1024) as f:
        f.write(HEADER)

        while True:
            if args.rows is not None and wrows >= args.rows:
                break
            if target_bytes is not None and wbytes >= target_bytes:
                break

            row = make_row(rng)
            buf.append(row)
            wrows += 1
            wbytes += len(row)

            # multi-GB files will eat RAM, not so optimal. 
            # so we should probably flush these in chunks.
            if len(buf) >= 50_000:
                f.write("".join(buf))
                buf.clear()

        if buf:
            f.write("".join(buf))
        print(f"Wrote {wrows:,} rows ({wbytes / (1024 * 1024):.2f} MiB) to {args.output}")

if __name__ == "__main__":
    main()