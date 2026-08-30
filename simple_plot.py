#!/usr/bin/env python3
"""
Simple plotting script for Echo traffic data
"""
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from datetime import datetime

def create_traffic_plot(csv_file):
    """Create a simple traffic plot from CSV data"""
    # Read the CSV file
    df = pd.read_csv(csv_file)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Sort by timestamp
    df = df.sort_values('timestamp')
    
    # Create 5-minute bins to aggregate data
    df.set_index('timestamp', inplace=True)
    traffic_5min = df.resample('5Min')['length'].sum()
    
    # Remove zero entries
    traffic_5min = traffic_5min[traffic_5min > 0]
    
    print(f"Data points after aggregation: {len(traffic_5min)}")
    print(f"Time range: {traffic_5min.index.min()} to {traffic_5min.index.max()}")
    
    # Create the plot
    plt.figure(figsize=(12, 6))
    plt.plot(traffic_5min.index, traffic_5min.values, 'b-', linewidth=1.5)
    
    plt.title('Echo Device Traffic Over Time')
    plt.xlabel('Time')
    plt.ylabel('Bytes per 5 minutes')
    plt.grid(True, alpha=0.3)
    
    # Format x-axis
    plt.xticks(rotation=45)
    
    # Save the plot
    plt.tight_layout()
    plt.savefig('echo_traffic_simple.png', dpi=100, bbox_inches='tight')
    print("Plot saved as: echo_traffic_simple.png")
    
    # Show basic statistics
    print(f"\nTraffic Statistics:")
    print(f"Total bytes: {traffic_5min.sum():,}")
    print(f"Average per 5-min interval: {traffic_5min.mean():.1f} bytes")
    print(f"Peak 5-min interval: {traffic_5min.max():,} bytes")

if __name__ == "__main__":
    import sys
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "sample_data/traffic_sample.csv"
    create_traffic_plot(csv_path)
