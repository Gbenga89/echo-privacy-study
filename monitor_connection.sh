#!/bin/bash
#
# monitor_connection.sh - Monitor Alexa device connection status
#

echo "=== Alexa Connection Monitor ==="
echo "Timestamp: $(date)"
echo

echo "=== Access Point Status ==="
sudo systemctl status hostapd --no-pager -l
echo

echo "=== DHCP Server Status ==="
sudo systemctl status dnsmasq --no-pager -l
echo

echo "=== Wireless Interfaces ==="
iw dev
echo

echo "=== Connected Devices ==="
iw dev ap0 station dump
echo

echo "=== Network Routes ==="
ip route show
echo

echo "=== Interface Addresses ==="
ip addr show ap0
echo

echo "=== Recent Hostapd Logs ==="
sudo journalctl -u hostapd --since "5 minutes ago" --no-pager
echo

echo "=== Recent DHCP Logs ==="
sudo journalctl -u dnsmasq --since "5 minutes ago" --no-pager
echo

echo "=== Active Connections ==="
ss -tuln | grep :53
ss -tuln | grep :67
echo

echo "=== End of Monitor ==="

