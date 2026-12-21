#!/usr/bin/env python3
"""Optional local plots from a short capture CSV.

These redraws do not match the thesis figures. The published charts are the
original PNGs in docs/figures/thesis/. Do not commit output from this script
in place of those files.
"""
from __future__ import print_function

import csv
import os
from collections import defaultdict
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(THIS_DIR)
OUT_DIR = os.path.join(ROOT, "docs", "figures")
DEFAULT_CSV = os.path.join(ROOT, "echo_traffic.csv")
ECHO_PREFIX = "192.168.4."

# Known remote services from reverse DNS on this lab export (no IPs on charts).
REMOTE_LABELS = {
    "108.156.14.87": "CloudFront (CDN)",
    "3.217.147.217": "Amazon AWS (EC2)",
    "35.172.2.224": "Amazon AWS (EC2)",
}


def parse_ts(value):
    if "." in value:
        return datetime.strptime(value[:26], "%Y-%m-%d %H:%M:%S.%f")
    return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")


def load_rows(path):
    rows = []
    with open(path) as handle:
        for raw in csv.DictReader(handle):
            raw["ts"] = parse_ts(raw["timestamp"])
            raw["length"] = int(raw["length"])
            rows.append(raw)
    if not rows:
        raise SystemExit("No rows in %s" % path)
    return rows


def remote_label(row):
    src, dst = row["src_ip"], row["dst_ip"]
    if src.startswith(ECHO_PREFIX):
        ip = dst
        named = row.get("dst_root") or ""
    else:
        ip = src
        named = ""
    if ip.startswith("224."):
        return "Multicast / mDNS"
    if ip in REMOTE_LABELS:
        return REMOTE_LABELS[ip]
    if named == "cloudfront.net":
        return "CloudFront (CDN)"
    if named == "amazonaws.com":
        return "Amazon AWS (EC2)"
    if named == "mcast.net":
        return "Multicast / mDNS"
    return "Other"


def style():
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#334155",
        "axes.labelcolor": "#0f172a",
        "text.color": "#0f172a",
        "xtick.color": "#334155",
        "ytick.color": "#334155",
        "grid.color": "#e2e8f0",
        "font.size": 10,
        "axes.titlesize": 13,
        "axes.titleweight": "semibold",
    })


def save(fig, name):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, name)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("Wrote", path)


def plot_traffic(rows):
    t0 = min(r["ts"] for r in rows)
    bins = defaultdict(int)
    for r in rows:
        sec = int((r["ts"] - t0).total_seconds() // 5) * 5
        bins[sec] += r["length"]
    xs = sorted(bins)
    ys = [bins[x] / 1024.0 for x in xs]
    fig, ax = plt.subplots(figsize=(10.5, 4.6))
    ax.bar(xs, ys, width=3.6, color="#2563eb", align="edge")
    ax.set_xlabel("Seconds from first packet (5 s bins)")
    ax.set_ylabel("Traffic (KB)")
    ax.set_title("Echo traffic over time (lab export, 1 Oct 2025)")
    ax.grid(True, axis="y", linestyle="--", alpha=0.7)
    fig.tight_layout()
    save(fig, "traffic_over_time.png")


def plot_destinations(rows):
    totals = defaultdict(int)
    for r in rows:
        totals[remote_label(r)] += r["length"]
    items = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    labels = [k for k, _ in items]
    values_kb = [v / 1024.0 for _, v in items]
    colors = ["#0f766e", "#1d4ed8", "#9333ea", "#64748b"][: len(items)]

    fig, ax = plt.subplots(figsize=(9.2, 4.4))
    bars = ax.barh(labels[::-1], values_kb[::-1], color=list(reversed(colors)))
    ax.set_xlabel("Traffic (KB)")
    ax.set_title("Traffic by remote service (bytes, both directions)")
    ax.grid(True, axis="x", linestyle="--", alpha=0.7)
    for bar, val, raw in zip(bars, values_kb[::-1], [v for _, v in items][::-1]):
        share = 100.0 * raw / sum(v for _, v in items)
        ax.text(val + max(values_kb) * 0.01, bar.get_y() + bar.get_height() / 2.0,
                "%.1f KB (%.1f%%)" % (val, share), va="center", fontsize=9)
    ax.set_xlim(0, max(values_kb) * 1.28)
    fig.tight_layout()
    save(fig, "destination_share.png")


def plot_protocol(rows):
    totals = defaultdict(int)
    for r in rows:
        proto = r["proto"] if r["proto"] not in ("", "N/A") else "Other"
        totals[proto] += r["length"]
    items = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    labels = [k for k, _ in items]
    values_kb = [v / 1024.0 for _, v in items]
    total = float(sum(v for _, v in items))
    colors = ["#1d4ed8", "#f59e0b", "#94a3b8"]
    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    bars = ax.bar(labels, values_kb, color=colors[: len(labels)], width=0.55)
    ax.set_ylabel("Traffic (KB)")
    ax.set_title("Protocol share by bytes")
    ax.grid(True, axis="y", linestyle="--", alpha=0.7)
    for bar, val, raw in zip(bars, values_kb, [v for _, v in items]):
        ax.text(bar.get_x() + bar.get_width() / 2.0, val + max(values_kb) * 0.02,
                "%.1f KB (%.1f%%)" % (val, 100.0 * raw / total), ha="center", fontsize=9)
    fig.tight_layout()
    save(fig, "protocol_share.png")


def plot_direction(rows):
    inbound = sum(r["length"] for r in rows if r["dst_ip"].startswith(ECHO_PREFIX))
    outbound = sum(r["length"] for r in rows if r["src_ip"].startswith(ECHO_PREFIX))
    other = sum(r["length"] for r in rows) - inbound - outbound
    labels = ["Inbound to Echo", "Outbound from Echo"]
    values = [inbound / 1024.0, outbound / 1024.0]
    if other:
        labels.append("Other")
        values.append(other / 1024.0)

    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    ax.bar(labels, values, color=["#0f766e", "#b45309", "#64748b"][: len(labels)], width=0.55)
    ax.set_ylabel("Traffic (KB)")
    ax.set_title("Inbound vs outbound volume")
    ax.grid(True, axis="y", linestyle="--", alpha=0.7)
    for i, v in enumerate(values):
        ax.text(i, v + max(values) * 0.02, "%.1f KB" % v, ha="center", fontsize=9)
    fig.tight_layout()
    save(fig, "direction_volume.png")


def plot_architecture():
    fig, ax = plt.subplots(figsize=(11.2, 4.4))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.4)
    ax.axis("off")
    ax.set_title("Capture architecture", pad=8)

    boxes = [
        (0.35, 1.5, 2.4, 1.5, "Amazon Echo\n(Wi-Fi client)", "#dbeafe"),
        (3.15, 1.5, 2.7, 1.5, "Raspberry Pi AP\nNAT + hostapd", "#ccfbf1"),
        (6.25, 1.5, 2.3, 1.5, "Internet\nAWS / CDN", "#fef3c7"),
        (3.15, 0.25, 2.7, 0.95, "tshark  ->  analyze.py", "#e2e8f0"),
    ]
    for x, y, w, h, text, color in boxes:
        ax.add_patch(FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12",
            linewidth=1.2, edgecolor="#334155", facecolor=color,
        ))
        ax.text(x + w / 2.0, y + h / 2.0, text, ha="center", va="center", fontsize=10)

    arrows = [
        ((2.75, 2.25), (3.15, 2.25), "WPA2"),
        ((5.85, 2.25), (6.25, 2.25), "eth0 NAT"),
        ((4.5, 1.5), (4.5, 1.2), ""),
    ]
    for (x1, y1), (x2, y2), label in arrows:
        ax.add_patch(FancyArrowPatch(
            (x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12,
            linewidth=1.4, color="#334155",
        ))
        if label:
            ax.text((x1 + x2) / 2.0, y1 + 0.22, label, ha="center", fontsize=8, color="#475569")
    fig.tight_layout()
    save(fig, "architecture.png")


def main():
    csv_path = DEFAULT_CSV if os.path.exists(DEFAULT_CSV) else os.path.join(ROOT, "sample_data", "traffic_sample.csv")
    print("Source", csv_path)
    style()
    rows = load_rows(csv_path)
    plot_traffic(rows)
    plot_destinations(rows)
    plot_protocol(rows)
    plot_direction(rows)
    plot_architecture()


if __name__ == "__main__":
    main()
