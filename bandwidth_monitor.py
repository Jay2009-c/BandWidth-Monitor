#!/usr/bin/env python3
"""
Real-Time Network Bandwidth Monitor
-----------------------------------
Shows live download/upload speed per network interface, totals, peak speeds
and a small bar graph. Optionally logs readings to a CSV file.

Usage:
    python bandwidth_monitor.py                 # all interfaces, 1 s refresh
    python bandwidth_monitor.py -i 0.5          # refresh every 0.5 s
    python bandwidth_monitor.py -n Wi-Fi        # one interface only
    python bandwidth_monitor.py --log usage.csv # also save to CSV
    python bandwidth_monitor.py --list          # list interfaces and exit

Works on Windows / Linux / macOS if `psutil` is installed (pip install psutil).
On Linux it also works without psutil (reads /proc/net/dev).
Press Ctrl+C to stop; a session summary is printed.
"""
import argparse
import csv
import os
import sys
import time
from datetime import datetime

try:
    import psutil
except ImportError:
    psutil = None


# ---------- data source ----------
def read_counters():
    """Return {interface: (bytes_received, bytes_sent)}."""
    if psutil is not None:
        return {n: (c.bytes_recv, c.bytes_sent)
                for n, c in psutil.net_io_counters(pernic=True).items()}
    path = "/proc/net/dev"
    if os.path.exists(path):
        data = {}
        with open(path) as f:
            for line in list(f)[2:]:
                name, stats = line.split(":", 1)
                cols = stats.split()
                data[name.strip()] = (int(cols[0]), int(cols[8]))
        return data
    sys.exit("psutil is required on this OS. Install it with: pip install psutil")


# ---------- formatting ----------
def fmt_bytes(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:7.2f} {unit}"
        n /= 1024
    return f"{n:7.2f} PB"


def fmt_speed(bps):
    return fmt_bytes(bps) + "/s"


def bar(value, peak, width=20):
    filled = int(width * value / peak) if peak > 0 else 0
    return "#" * filled + "-" * (width - filled)


def clear():
    os.system("cls" if os.name == "nt" else "clear")


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser(description="Real-time network bandwidth monitor")
    ap.add_argument("-i", "--interval", type=float, default=1.0, help="refresh seconds (default 1)")
    ap.add_argument("-n", "--nic", help="monitor only this interface")
    ap.add_argument("--log", metavar="FILE", help="append readings to a CSV file")
    ap.add_argument("--count", type=int, default=0, help="stop after N samples (0 = run forever)")
    ap.add_argument("--list", action="store_true", help="list interfaces and exit")
    args = ap.parse_args()

    counters = read_counters()
    if args.list:
        print("Interfaces:", ", ".join(sorted(counters)))
        return
    if args.nic and args.nic not in counters:
        sys.exit(f"Interface '{args.nic}' not found. Use --list to see options.")

    writer = None
    if args.log:
        new = not os.path.exists(args.log)
        logf = open(args.log, "a", newline="")
        writer = csv.writer(logf)
        if new:
            writer.writerow(["timestamp", "interface", "download_Bps", "upload_Bps"])

    start_counters = counters
    prev, prev_t = counters, time.time()
    peak_down = peak_up = 0.0
    samples = 0

    try:
        while True:
            time.sleep(args.interval)
            cur, now = read_counters(), time.time()
            dt = now - prev_t
            rows, tot_d, tot_u = [], 0.0, 0.0

            for nic in sorted(cur):
                if args.nic and nic != args.nic:
                    continue
                if nic not in prev:
                    continue
                d = max(cur[nic][0] - prev[nic][0], 0) / dt
                u = max(cur[nic][1] - prev[nic][1], 0) / dt
                rows.append((nic, d, u))
                tot_d += d
                tot_u += u
                if writer:
                    writer.writerow([datetime.now().isoformat(timespec="seconds"), nic, int(d), int(u)])

            peak_down, peak_up = max(peak_down, tot_d), max(peak_up, tot_u)
            samples += 1

            clear()
            print("=== Network Bandwidth Monitor ===   "
                  f"{datetime.now():%H:%M:%S}   (Ctrl+C to quit)\n")
            print(f"{'Interface':<16}{'Download':>16}{'Upload':>16}")
            print("-" * 48)
            for nic, d, u in rows:
                print(f"{nic[:15]:<16}{fmt_speed(d):>16}{fmt_speed(u):>16}")
            print("-" * 48)
            print(f"{'TOTAL':<16}{fmt_speed(tot_d):>16}{fmt_speed(tot_u):>16}\n")
            print(f"Down [{bar(tot_d, peak_down)}] peak {fmt_speed(peak_down).strip()}")
            print(f"Up   [{bar(tot_u, peak_up)}] peak {fmt_speed(peak_up).strip()}")
            if writer:
                logf.flush()
                print(f"\nLogging to {args.log}")

            prev, prev_t = cur, now
            if args.count and samples >= args.count:
                break
    except KeyboardInterrupt:
        pass

    # session summary
    end = read_counters()
    names = [n for n in end if (not args.nic or n == args.nic) and n in start_counters]
    rx = sum(end[n][0] - start_counters[n][0] for n in names)
    tx = sum(end[n][1] - start_counters[n][1] for n in names)
    print("\n--- Session summary ---")
    print(f"Downloaded: {fmt_bytes(rx).strip()}   Uploaded: {fmt_bytes(tx).strip()}")
    print(f"Peak down: {fmt_speed(peak_down).strip()}   Peak up: {fmt_speed(peak_up).strip()}")
    if writer:
        logf.close()


if __name__ == "__main__":
    main()
