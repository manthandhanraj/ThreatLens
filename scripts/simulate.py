"""Phase 8 — safe synthetic event simulator.

Continuously generates synthetic security events (no real systems touched) and
streams them to the running API, so the dashboard updates live. Mixes benign
traffic with recognisable attack scenarios: brute force, port scan, DoS flood,
traffic spike.

Usage:
    python scripts/simulate.py --url http://localhost:8000 --rate 3 --duration 120
    python scripts/simulate.py --once 20        # send a single batch and exit
"""
from __future__ import annotations

import argparse
import random
import time

import httpx

SUSPICIOUS = ["45.9.2.7", "185.220.101.4", "103.75.190.22", "91.219.236.19"]
INTERNAL = ["10.0.0.9", "10.0.0.15", "192.168.1.22", "192.168.1.40"]


def normal_event():
    return {
        "source_ip": random.choice(INTERNAL), "protocol_type": "tcp",
        "service": random.choice(["http", "smtp", "domain_u", "ftp_data"]),
        "flag": "SF", "src_bytes": random.randint(100, 4000),
        "dst_bytes": random.randint(100, 6000), "count": random.randint(1, 20),
        "srv_count": random.randint(1, 20), "serror_rate": 0.0,
        "same_srv_rate": 1.0, "logged_in": 1,
    }


def brute_force():
    return {
        "source_ip": random.choice(SUSPICIOUS), "protocol_type": "tcp",
        "service": random.choice(["ftp", "telnet", "ssh"]), "flag": "SF",
        "num_failed_logins": random.randint(3, 5), "logged_in": 0,
        "count": random.randint(20, 80), "src_bytes": random.randint(50, 300),
    }


def port_scan():
    return {
        "source_ip": random.choice(SUSPICIOUS), "protocol_type": "tcp",
        "service": "private", "flag": "REJ", "count": random.randint(30, 200),
        "srv_count": random.randint(1, 5), "rerror_rate": 1.0,
        "diff_srv_rate": 0.9, "dst_host_count": 255,
        "dst_host_srv_count": random.randint(1, 15),
    }


def dos_flood():
    return {
        "source_ip": random.choice(SUSPICIOUS), "protocol_type": "tcp",
        "service": "private", "flag": "S0", "count": random.randint(300, 511),
        "srv_count": random.randint(300, 511), "serror_rate": 1.0,
        "same_srv_rate": 1.0, "dst_host_count": 255, "dst_host_serror_rate": 1.0,
    }


SCENARIOS = [(normal_event, 0.55), (dos_flood, 0.18),
             (port_scan, 0.15), (brute_force, 0.12)]


def pick():
    r, acc = random.random(), 0.0
    for fn, w in SCENARIOS:
        acc += w
        if r <= acc:
            return fn()
    return normal_event()


def send_batch(url, n):
    events = [pick() for _ in range(n)]
    r = httpx.post(f"{url}/api/detect/batch", json=events, timeout=30)
    r.raise_for_status()
    data = r.json()
    levels = {}
    for d in data:
        levels[d["risk_level"]] = levels.get(d["risk_level"], 0) + 1
    return len(data), levels


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8000")
    ap.add_argument("--rate", type=int, default=3, help="events per second")
    ap.add_argument("--duration", type=int, default=60, help="seconds to run")
    ap.add_argument("--once", type=int, default=0, help="send one batch of N and exit")
    args = ap.parse_args()

    if args.once:
        n, levels = send_batch(args.url, args.once)
        print(f"sent {n} events -> {levels}")
        return 0

    print(f"streaming ~{args.rate}/s to {args.url} for {args.duration}s (Ctrl+C to stop)")
    end = time.time() + args.duration
    total = 0
    try:
        while time.time() < end:
            n, levels = send_batch(args.url, max(1, args.rate))
            total += n
            print(f"  +{n:2d}  {levels}   (total {total})")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nstopped")
    print(f"done — {total} events sent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
