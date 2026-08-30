#!/usr/bin/env bash
#
# setup_ap.sh — Configure Raspberry Pi as a Wi‑Fi Access Point with NAT
#
# What this script does (idempotent-ish):
# - Installs required packages (hostapd, dnsmasq, iptables-persistent, capture tools)
# - Reads network settings from config.yaml
# - Configures a static IP on the Wi‑Fi interface
# - Writes clean hostapd and dnsmasq configs
# - Enables IPv4 forwarding and NAT to the uplink interface
# - Enables and starts hostapd + dnsmasq
#
# Requirements:
# - Run on Raspberry Pi OS / Debian-based distro with sudo privileges
# - config.yaml present next to this script (see Echo-Privacy-study/config.yaml)
# - yq installed (to read YAML)

set -euo pipefail

CFG="config.yaml"

# --- Helpers ---------------------------------------------------------------
need() { command -v "$1" >/dev/null 2>&1 || { echo "Missing $1"; exit 1; }; }
info() { echo "[INFO] $*"; }
warn() { echo "[WARN] $*"; }
die()  { echo "[ERROR] $*" >&2; exit 1; }

need yq || { echo "Please: sudo apt-get install -y yq || pip install yq"; exit 1; }

WLAN_IFACE=$(yq '.wlan_iface' "$CFG")
UPLINK_IFACE=$(yq '.uplink_iface' "$CFG")
SSID=$(yq '.ap_ssid' "$CFG")
PASS=$(yq '.ap_pass' "$CFG")
SUBNET=$(yq '.ap_subnet_cidr' "$CFG")
GATEWAY=$(yq '.ap_gateway' "$CFG")
DHCP_START=$(yq '.ap_dhcp_range_start' "$CFG")
DHCP_END=$(yq '.ap_dhcp_range_end' "$CFG")

# Basic validation to catch missing/empty values early
[ -n "$WLAN_IFACE" ] || die "wlan_iface missing in $CFG"
[ -n "$UPLINK_IFACE" ] || die "uplink_iface missing in $CFG"
[ -n "$SSID" ] || die "ap_ssid missing in $CFG"
[ -n "$PASS" ] || die "ap_pass missing in $CFG"
[ -n "$GATEWAY" ] || die "ap_gateway missing in $CFG"
[ -n "$DHCP_START" ] || die "ap_dhcp_range_start missing in $CFG"
[ -n "$DHCP_END" ] || die "ap_dhcp_range_end missing in $CFG"

info "Installing packages..."
sudo apt-get update
sudo apt-get install -y hostapd dnsmasq iptables-persistent tshark tcpdump python3-pip

# Stop services while we configure
info "Stopping hostapd/dnsmasq while configuring..."
sudo systemctl stop hostapd || true
sudo systemctl stop dnsmasq || true

# Configure static IP for the AP interface via dhcpcd (if present)
info "Setting static IP $GATEWAY/24 on $WLAN_IFACE via dhcpcd..."
sudo bash -c "cat >/etc/dhcpcd.conf <<EOF
interface $WLAN_IFACE
static ip_address=$GATEWAY/24
nohook wpa_supplicant
EOF"
sudo systemctl restart dhcpcd || warn "dhcpcd not present/restarted; ensure $WLAN_IFACE has $GATEWAY/24"

# hostapd configuration (2.4 GHz WPA2-PSK)
info "Writing /etc/hostapd/hostapd.conf for SSID '$SSID'..."
sudo bash -c "cat >/etc/hostapd/hostapd.conf <<EOF
interface=$WLAN_IFACE
driver=nl80211
ssid=$SSID
hw_mode=g
channel=6
wmm_enabled=1
macaddr_acl=0
auth_algs=1
ignore_broadcast_ssid=0
wpa=2
wpa_passphrase=$PASS
wpa_key_mgmt=WPA-PSK
rsn_pairwise=CCMP
EOF"
sudo sed -i 's|^#\?DAEMON_CONF.*|DAEMON_CONF="/etc/hostapd/hostapd.conf"|' /etc/default/hostapd

# dnsmasq DHCP for the AP subnet
info "Configuring dnsmasq for $WLAN_IFACE ($DHCP_START - $DHCP_END)..."
sudo mv /etc/dnsmasq.conf /etc/dnsmasq.conf.backup 2>/dev/null || true
sudo bash -c "cat >/etc/dnsmasq.conf <<EOF
interface=$WLAN_IFACE
dhcp-range=$DHCP_START,$DHCP_END,255.255.255.0,24h
dhcp-option=3,$GATEWAY
dhcp-option=6,1.1.1.1,8.8.8.8
log-queries
log-dhcp
EOF"

# IP forwarding + NAT
info "Enabling IPv4 forwarding and configuring NAT to $UPLINK_IFACE..."
sudo sed -i 's/#*net.ipv4.ip_forward=.*/net.ipv4.ip_forward=1/' /etc/sysctl.conf
sudo sysctl -w net.ipv4.ip_forward=1 >/dev/null

sudo iptables -t nat -A POSTROUTING -o "$UPLINK_IFACE" -j MASQUERADE || true
sudo iptables -A FORWARD -i "$UPLINK_IFACE" -o "$WLAN_IFACE" -m state --state RELATED,ESTABLISHED -j ACCEPT || true
sudo iptables -A FORWARD -i "$WLAN_IFACE" -o "$UPLINK_IFACE" -j ACCEPT || true
sudo netfilter-persistent save || warn "Could not persist iptables rules; continuing"

# Enable services on boot and start now
info "Enabling and starting hostapd + dnsmasq..."
sudo systemctl unmask hostapd || true
sudo systemctl enable hostapd dnsmasq
sudo systemctl start hostapd dnsmasq

info "AP up. SSID: $SSID  Pass: $PASS"
