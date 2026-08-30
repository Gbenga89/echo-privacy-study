#!/usr/bin/env python3
"""
analyze.py — End-to-end analyzer for Echo traffic captured on a Raspberry Pi AP.

Features:
- Finds the latest pcap from capture_dir (rotating files supported).
- Optionally discovers Echo IP/MAC by "top talker" if not provided.
- Extracts flows (timestamp, src/dst, proto, length).
- Resolves destination domains (best-effort; does not block analysis).
- Produces CSV summaries and simple plots.
- Optional Flask dashboard (--serve) for live-ish inspection.
- Scenario annotation (manual CLI or via web endpoint) for experiment tagging.

Run:
  python3 analyze.py --summary
  python3 analyze.py --plot
  python3 analyze.py --annotate wake_word "Said Alexa"
  python3 analyze.py --serve

"""
import argparse
import glob
import os
import sys
from datetime import datetime
from collections import Counter

import yaml
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt

try:
    import pyshark
except Exception as e:
    print("Pyshark not available or tshark missing. Install tshark & pyshark.", file=sys.stderr)
    raise

import socket
import tldextract

# ---------- Configuration & constants ----------
THIS_DIR = os.path.dirname(os.path.abspath(__file__))

def load_cfg():
    """Load YAML configuration that lives next to this script.

    Returns a plain dict. Callers should use .get with sensible defaults.
    """
    with open(os.path.join(THIS_DIR, "config.yaml"), "r") as f:
        return yaml.safe_load(f)

CFG = load_cfg()
CAP_DIR = CFG.get("capture_dir", "/var/log/echocap")
ECHO_IP = (CFG.get("echo_ip") or "").strip()
ECHO_MAC = (CFG.get("echo_mac") or "").strip()
ANNOT_FILE = os.path.join(THIS_DIR, "annotations.csv")

# ---------- Helpers ----------
def latest_pcap(path):
    """Return newest capture file in path (supports .pcap/.pcapng rotations)."""
    files = sorted(glob.glob(os.path.join(path, "*.pcap*")), key=os.path.getmtime, reverse=True)
    return files[0] if files else None

def reverse_dns(ip):
    """Best-effort reverse DNS; return empty string on failure."""
    try:
        name, _, _ = socket.gethostbyaddr(ip)
        return name
    except Exception:
        return ""

def domain_root(hostname):
    """Map a hostname to its registrable root (example: a.b.amazonaws.com -> amazonaws.com)."""
    if not hostname:
        return ""
    ext = tldextract.extract(hostname)
    if not ext.domain:
        return hostname
    return ".".join([ext.domain, ext.suffix]) if ext.suffix else ext.domain

def sniff_to_df(pcap_path, echo_ip=None, echo_mac=None, limit=None):
    """Parse packets from a pcap into a pandas DataFrame.

    Filters to IP frames. Optionally narrows to a specific Echo IP/MAC. If
    limit is provided, stops after that many rows.
    """
    display = "ip"  # only IP frames
    cap = pyshark.FileCapture(pcap_path, display_filter=display, keep_packets=False)

    rows = []
    n = 0
    for pkt in cap:
        try:
            ts = pd.to_datetime(pkt.sniff_time)
            src = pkt.ip.src
            dst = pkt.ip.dst
            length = int(getattr(pkt, "length", getattr(pkt.ip, "len", 0)))
            proto = getattr(pkt, "transport_layer", "N/A") or "N/A"
            src_mac = getattr(getattr(pkt, "eth", None), "src", "")
            dst_mac = getattr(getattr(pkt, "eth", None), "dst", "")

            if echo_ip and not (src == echo_ip or dst == echo_ip):
                continue
            if echo_mac and not (src_mac == echo_mac or dst_mac == echo_mac):
                continue

            rows.append({
                "timestamp": ts,
                "src_ip": src,
                "dst_ip": dst,
                "src_mac": src_mac,
                "dst_mac": dst_mac,
                "proto": proto,
                "length": length
            })
            n += 1
            if limit and n >= limit:
                break
        except Exception:
            continue

    cap.close()
    if not rows:
        return pd.DataFrame(columns=["timestamp","src_ip","dst_ip","src_mac","dst_mac","proto","length"])
    df = pd.DataFrame(rows)
    df.sort_values("timestamp", inplace=True)
    return df

def discover_echo(df):
    """Guess Echo IP by simple top-talker heuristic (excludes gateway/DNS)."""
    if df.empty:
        return "", ""
    all_ips = list(df["src_ip"].tolist()) + list(df["dst_ip"].tolist())
    common = Counter(all_ips).most_common(8)

    excludes = set()
    excludes.add(CFG.get("ap_gateway"))
    excludes.update(["1.1.1.1", "8.8.8.8", "8.8.4.4"])

    candidates = [ip for ip, _ in common if ip and ip not in excludes]
    return (candidates[0] if candidates else ""), ""

def enrich_dest(df):
    """Add reverse DNS and registrable root domain for destination IPs."""
    uniques = df["dst_ip"].unique().tolist()
    mapping = {ip: reverse_dns(ip) for ip in uniques}
    df["dst_host"] = df["dst_ip"].map(mapping)
    df["dst_root"] = df["dst_host"].map(domain_root)
    return df

def summarize(df):
    """Aggregate simple metrics and top peers/domains from a packet DataFrame."""
    if df.empty:
        return {"total_packets": 0, "total_bytes": 0, "by_proto": {}, "top_peers": [], "top_domains": []}
    total_bytes = int(df["length"].sum())
    by_proto = df.groupby("proto")["length"].sum().sort_values(ascending=False).to_dict()
    top_peers = (df.groupby("dst_ip")["length"].sum().sort_values(ascending=False).head(10).reset_index().values.tolist())
    if "dst_root" not in df.columns:
        df = enrich_dest(df)
    top_domains = (df.groupby("dst_root")["length"].sum().sort_values(ascending=False).head(10).reset_index().values.tolist())
    return {
        "total_packets": len(df),
        "total_bytes": total_bytes,
        "by_proto": by_proto,
        "top_peers": top_peers,
        "top_domains": top_domains
    }

# ---------- Annotations ----------
def add_annotation(scenario, note=""):
    """Append a timestamped annotation row to annotations.csv (creates if missing)."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header = "timestamp,scenario,note\n"
    row = f"{ts},{scenario},{note}\n"
    if not os.path.exists(ANNOT_FILE):
        with open(ANNOT_FILE, "w") as f:
            f.write(header)
    with open(ANNOT_FILE, "a") as f:
        f.write(row)
    print(f"Annotated: {ts} [{scenario}] {note}")

def load_annotations():
    """Return annotations as a DataFrame with parsed timestamps (empty if none)."""
    if not os.path.exists(ANNOT_FILE):
        return pd.DataFrame(columns=["timestamp","scenario","note"])
    df = pd.read_csv(ANNOT_FILE, parse_dates=["timestamp"])
    return df

def plot_timeseries(df, title="Echo Traffic (bytes/min)"):
    """Plot bytes-per-minute time series and overlay scenario annotations."""
    if df.empty:
        print("No data to plot.")
        return
    ts = df[["timestamp","length"]].copy()
    ts.set_index("timestamp", inplace=True)
    
    # Determine appropriate resampling based on data duration
    duration = ts.index.max() - ts.index.min()
    if duration.total_seconds() > 3600:  # More than 1 hour
        resample_freq = "5Min"  # 5-minute intervals
        ylabel = "Bytes per 5 minutes"
    else:
        resample_freq = "1Min"  # 1-minute intervals  
        ylabel = "Bytes per minute"
    
    per_interval = ts.resample(resample_freq).sum()
    # Remove zero entries to reduce plot complexity
    per_interval = per_interval[per_interval['length'] > 0]
    
    # Create a fixed-size figure
    plt.figure(figsize=(12, 6))
    ax = per_interval.plot(kind="line", y='length')

    # Overlay annotations
    ann = load_annotations()
    for _, row in ann.iterrows():
        ax.axvline(row["timestamp"], color="red", linestyle="--", alpha=0.6)
        ax.text(row["timestamp"], per_interval['length'].max(), row["scenario"],
                rotation=90, verticalalignment="bottom", fontsize=8, color="red")

    plt.title(title)
    plt.xlabel("Time")
    plt.ylabel(ylabel)
    plt.tight_layout()
    
    # Save plot to file
    plot_filename = "echo_traffic_plot.png"
    plt.savefig(plot_filename, dpi=100, bbox_inches='tight')
    print(f"Plot saved to: {plot_filename}")
    
    # Also try to show (will work if display available)
    try:
        plt.show()
    except:
        print("Display not available, plot saved to file only.")

def export_csv(df, path):
    """Write the detailed rows to a CSV file and print a short confirmation."""
    df.to_csv(path, index=False)
    print(f"Exported {len(df)} rows -> {path}")

# ---------- CLI ----------
def main():
    parser = argparse.ArgumentParser(
        description="Analyze Amazon Echo traffic captured by the Raspberry Pi AP",
        epilog="Examples: \n"
               "  python3 analyze.py --summary\n"
               "  python3 analyze.py --plot --pcap /tmp/echo_capture.pcap\n"
               "  python3 analyze.py --export out.csv --pcap /tmp/echo.pcap\n"
               "  python3 analyze.py --annotate wake_word 'Said Alexa'",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument("--pcap", help="Path to pcap (default: newest file in capture_dir)")
    parser.add_argument("--summary", action="store_true", help="Print textual summary to stdout")
    parser.add_argument("--plot", action="store_true", help="Show bytes/min plot (or save if headless)")
    parser.add_argument("--export", help="Export detailed rows to CSV at the given path")
    parser.add_argument("--serve", action="store_true", help="Run a small Flask dashboard on dashboard_host:dashboard_port")
    parser.add_argument("--annotate", nargs=2, metavar=("SCENARIO","NOTE"), help="Append an annotation row")
    args = parser.parse_args()

    if args.annotate:
        scenario, note = args.annotate
        add_annotation(scenario, note)
        sys.exit(0)

    pcap = args.pcap or latest_pcap(CAP_DIR)
    if not pcap or not os.path.exists(pcap):
        print(f"No pcap found in {CAP_DIR}. Is capture running?")
        sys.exit(1)

    echo_ip = ECHO_IP
    echo_mac = ECHO_MAC

    print(f"[{datetime.now().isoformat()}] Loading {pcap} ...")
    df = sniff_to_df(pcap, echo_ip=echo_ip, echo_mac=echo_mac)

    if not echo_ip and not echo_mac:
        guess_ip, _ = discover_echo(df)
        if guess_ip:
            echo_ip = guess_ip
            print(f"Guessed Echo IP: {echo_ip}. Re-filtering …")
            df = df[(df["src_ip"] == echo_ip) | (df["dst_ip"] == echo_ip)].copy()

    df = enrich_dest(df)

    if args.summary:
        s = summarize(df)
        print("\n=== SUMMARY ===")
        print(f"Packets: {s['total_packets']:,}")
        print(f"Bytes:    {s['total_bytes']:,}")
        print("\nBy Protocol (bytes):")
        for k,v in s["by_proto"].items():
            print(f"  {k:>5} : {v:,}")
        print("\nTop Destination IPs (bytes):")
        for ip, b in s["top_peers"]:
            print(f"  {ip:<22} {b:,}")
        print("\nTop Domains (bytes):")
        for dom, b in s["top_domains"]:
            print(f"  {dom:<30} {b:,}")

    if args.plot:
        plot_timeseries(df)

    if args.export:
        export_csv(df, args.export)

    if args.serve:
        from flask import Flask, render_template_string
        app = Flask(__name__)

        def fresh():
            p = latest_pcap(CAP_DIR)
            d = sniff_to_df(p, echo_ip=echo_ip, echo_mac=echo_mac, limit=50000)
            d = enrich_dest(d)
            return d, summarize(d)

        @app.route("/")
        def index():
            d, s = fresh()
            ann = load_annotations().to_dict(orient="records")
            html = """
            <html><head><title>Echo Dashboard</title>
            <meta http-equiv="refresh" content="10">
            <style>
            body { font-family: system-ui, sans-serif; margin: 24px; }
            table { border-collapse: collapse; }
            th, td { border: 1px solid #ddd; padding: 6px 10px; }
            h2 { margin-top: 28px; }
            </style>
            </head><body>
            <h1>Echo Traffic Dashboard</h1>
            <p>Packets: {{packets}} &nbsp; | &nbsp; Bytes: {{bytes}}</p>

            <h2>Top Domains</h2>
            <table>
            <tr><th>Domain</th><th>Bytes</th></tr>
            {% for dom, b in top_domains %}
              <tr><td>{{dom}}</td><td>{{"{:,}".format(b)}}</td></tr>
            {% endfor %}
            </table>

            <h2>Top Dest IPs</h2>
            <table>
            <tr><th>IP</th><th>Bytes</th></tr>
            {% for ip, b in top_peers %}
              <tr><td>{{ip}}</td><td>{{"{:,}".format(b)}}</td></tr>
            {% endfor %}
            </table>

            <h2>Recent Packets (last {{n}})</h2>
            <table>
            <tr><th>Time</th><th>Src</th><th>Dst</th><th>Proto</th><th>Len</th><th>Dst Host</th></tr>
            {% for r in recent %}
              <tr>
                <td>{{r.timestamp}}</td>
                <td>{{r.src_ip}}</td>
                <td>{{r.dst_ip}}</td>
                <td>{{r.proto}}</td>
                <td>{{r.length}}</td>
                <td>{{r.dst_host}}</td>
              </tr>
            {% endfor %}
            </table>

            <h2>Annotations</h2>
            <table>
            <tr><th>Time</th><th>Scenario</th><th>Note</th></tr>
            {% for a in annotations %}
              <tr><td>{{a.timestamp}}</td><td>{{a.scenario}}</td><td>{{a.note}}</td></tr>
            {% endfor %}
            </table>

            </body></html>
            """
            recent = d.tail(200).to_dict(orient="records")
            return render_template_string(html,
                packets=s["total_packets"], bytes="{:,}".format(s["total_bytes"]),
                top_domains=s["top_domains"], top_peers=s["top_peers"],
                recent=recent, n=len(recent), annotations=ann)

        @app.route("/annotate/<scenario>")
        def annotate_route(scenario):
            note = f"From web at {datetime.now().strftime('%H:%M:%S')}"
            add_annotation(scenario, note)
            return f"Annotated {scenario} at {note}"

        host = CFG.get("dashboard_host", "0.0.0.0")
        port = int(CFG.get("dashboard_port", 8050))
        print(f"Serving dashboard on http://{host}:{port}")
        app.run(host=host, port=port)

if __name__ == "__main__":
    main()
