#!/bin/bash
#
# Demo Script for Echo Privacy Study Presentation
# Run this during your presentation to demonstrate the system
#

echo "=========================================="
echo "🎯 Echo Privacy Study - Live Demo"
echo "=========================================="
echo

# Function to pause and wait for user
pause() {
    echo
    read -p "Press Enter to continue..."
    echo
}

echo "1️⃣  SYSTEM STATUS CHECK"
echo "----------------------------------------"
echo "Checking if Access Point is running..."
sudo systemctl status hostapd --no-pager -l | head -10
echo
echo "Wireless interface status:"
iw dev ap0 info
pause

echo "2️⃣  CONNECTED DEVICES"
echo "----------------------------------------"
echo "Checking for connected Echo devices..."
iw dev ap0 station dump
echo
echo "Network configuration:"
ip addr show ap0
pause

echo "3️⃣  PACKET CAPTURE STATUS"
echo "----------------------------------------"
echo "Available capture files:"
ls -lah /tmp/echo_capture_*.pcap | tail -5
echo
echo "Latest capture file size:"
ls -lah /tmp/echo_capture_*.pcap | tail -1
pause

echo "4️⃣  TRAFFIC ANALYSIS"
echo "----------------------------------------"
echo "Analyzing latest traffic data..."
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
if [ -f venv/bin/activate ]; then
    source venv/bin/activate
elif [ -f .venv/bin/activate ]; then
    source .venv/bin/activate
fi

# Get the latest non-empty pcap file
LATEST_PCAP=$(find /tmp -name "echo_capture_*.pcap" -size +1000c | sort | tail -1)
echo "Using capture file: $LATEST_PCAP"
echo

if [ -n "$LATEST_PCAP" ]; then
    echo "📊 Traffic Summary:"
    python3 analyze.py --summary --pcap "$LATEST_PCAP"
    pause
    
    echo "5️⃣  DATA EXPORT"
    echo "----------------------------------------"
    echo "Exporting traffic data to CSV..."
    python3 analyze.py --export presentation_demo.csv --pcap "$LATEST_PCAP"
    echo
    echo "Sample of exported data:"
    head -5 presentation_demo.csv
    echo "..."
    echo "Total records: $(wc -l < presentation_demo.csv) lines"
    pause
    
    echo "6️⃣  TRAFFIC VISUALIZATION"
    echo "----------------------------------------"
    echo "Generating traffic plot..."
    python3 simple_plot.py
    echo
    echo "Plot saved as: echo_traffic_simple.png"
    echo "File size: $(ls -lah echo_traffic_simple.png | awk '{print $5}')"
    
else
    echo "⚠️  No suitable capture files found. Starting new capture..."
    echo "This would normally show live traffic analysis."
fi

pause

echo "7️⃣  SYSTEM MONITORING"
echo "----------------------------------------"
echo "Real-time system status:"
./monitor_connection.sh | head -30

echo
echo "=========================================="
echo "✅ Demo Complete!"
echo "=========================================="
echo
echo "Key Achievements Demonstrated:"
echo "• ✅ Stable Access Point operation"
echo "• ✅ Echo device connection"
echo "• ✅ Continuous packet capture"
echo "• ✅ Automated traffic analysis"
echo "• ✅ Data export capabilities"
echo "• ✅ Traffic visualization"
echo
echo "Ready for questions! 🎤"
