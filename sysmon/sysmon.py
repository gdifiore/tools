#!/usr/bin/env python3

import time
import argparse
import sys
from datetime import datetime

import tkinter as tk
import psutil

def run_overlay(interval):
    """Run as a transparent overlay window"""
    import threading

    root = tk.Tk()
    root.title("sysmon")
    root.attributes('-topmost', True)
    root.attributes('-alpha', 0.85)
    root.overrideredirect(True)  # Remove window decorations

    # Dark background with light text
    root.configure(bg='#1a1a1a')

    label = tk.Label(
        root,
        text="Loading...",
        font=('monospace', 11, 'bold'),
        fg='#00ff00',
        bg='#1a1a1a',
        padx=10,
        pady=5
    )
    label.pack()

    # Position at top-left
    root.geometry('+10+10')

    # Dragging support
    def start_drag(event):
        root._drag_x = event.x
        root._drag_y = event.y

    def do_drag(event):
        x = root.winfo_x() + event.x - root._drag_x
        y = root.winfo_y() + event.y - root._drag_y
        root.geometry(f'+{x}+{y}')

    label.bind('<Button-1>', start_drag)
    label.bind('<B1-Motion>', do_drag)

    # Close on right-click (bind to both label and root)
    def close_app(event):
        root.quit()
        root.destroy()

    label.bind('<Button-3>', close_app)
    root.bind('<Button-3>', close_app)

    # Shared state for background updates
    stats_text = ["Loading..."]

    def fetch_stats():
        """Fetch stats in background thread"""
        while True:
            try:
                # Get temps once (this is the slow call)
                temps = psutil.sensors_temperatures()
                cpu_temp = get_cpu_temp_from(temps)
                gpu_temp = get_gpu_temp_from(temps)
                freq = get_cpu_freq()
                mem = get_memory_usage()
                stats_text[0] = f"CPU: {freq} {cpu_temp} | GPU: {gpu_temp} | RAM: {mem}"
            except:
                pass
            time.sleep(interval)

    # Start background fetch thread
    thread = threading.Thread(target=fetch_stats, daemon=True)
    thread.start()

    def update_label():
        label.config(text=stats_text[0])
        root.after(200, update_label)  # Update UI frequently, data fetched in background

    update_label()
    root.mainloop()

def get_cpu_freq():
    """Get current CPU frequency in GHz"""
    freq = psutil.cpu_freq()
    if freq:
        return f"{freq.current / 1000:.1f} GHz"
    return "N/A"

def get_cpu_temp_from(temps):
    """Get CPU temperature from pre-fetched temps dict"""
    try:
        if 'k10temp' in temps:  # AMD CPU
            for entry in temps['k10temp']:
                if 'Tctl' in entry.label or 'Tdie' in entry.label:
                    return f"{entry.current:.1f} C"
        elif 'coretemp' in temps:  # Intel CPU
            for entry in temps['coretemp']:
                if 'Package' in entry.label:
                    return f"{entry.current:.1f} C"
        # Fallback: return first available temp
        for name, entries in temps.items():
            if entries:
                return f"{entries[0].current:.1f} C"
    except:
        pass
    return "N/A"

def get_cpu_temp():
    """Get CPU temperature in Celsius"""
    try:
        temps = psutil.sensors_temperatures()
        return get_cpu_temp_from(temps)
    except:
        return "N/A"

def get_gpu_temp_from(temps):
    """Get GPU temperature from pre-fetched temps dict"""
    try:
        gpu_temps = []

        # Check for AMD GPU
        if 'amdgpu' in temps:
            for entry in temps['amdgpu']:
                if 'edge' in entry.label.lower() or 'junction' in entry.label.lower():
                    gpu_temps.append(entry.current)

        # Check for NVIDIA GPU
        elif 'nvidia' in temps:
            for entry in temps['nvidia']:
                gpu_temps.append(entry.current)

        if gpu_temps:
            avg_temp = sum(gpu_temps) / len(gpu_temps)
            return f"{avg_temp:.1f} C"
    except:
        pass
    return "N/A"

def get_gpu_temp():
    """Get GPU temperature in Celsius"""
    try:
        temps = psutil.sensors_temperatures()
        return get_gpu_temp_from(temps)
    except:
        return "N/A"

def get_disk_usage():
    """Get disk usage for root partition"""
    disk = psutil.disk_usage('/')
    total_gb = disk.total / (1024**3)
    used_gb = disk.used / (1024**3)
    return f"{total_gb:.1f} GB/{used_gb:.1f} GB"

def get_memory_usage():
    """Get RAM usage"""
    mem = psutil.virtual_memory()
    total_gb = mem.total / (1024**3)
    used_gb = mem.used / (1024**3)
    return f"{used_gb:.1f}/{total_gb:.1f} GB"

def get_timestamp():
    """Get current timestamp"""
    return datetime.now().strftime("%a %b %d %I:%M:%S %p")

def get_stats():
    """Collect all system stats and return formatted output"""
    cpu_freq = get_cpu_freq()
    cpu_temp = get_cpu_temp()
    gpu_temp = get_gpu_temp()
    disk = get_disk_usage()
    ram = get_memory_usage()
    timestamp = get_timestamp()

    return (
        f"CPU: [{cpu_freq}] [{cpu_temp}] | "
        f"GPU: [{gpu_temp}] | "
        f"DISK: [{disk}] | "
        f"RAM: [{ram}] | "
        f"TIME: [{timestamp}]"
    )

def main():
    parser = argparse.ArgumentParser(description='System monitor utility')
    parser.add_argument('-w', '--watch', action='store_true',
                        help='Continuous monitoring mode')
    parser.add_argument('-o', '--overlay', action='store_true',
                        help='Run as transparent overlay window')
    parser.add_argument('-i', '--interval', type=float, default=2.0,
                        help='Refresh interval in seconds (default: 2.0)')
    args = parser.parse_args()

    if args.overlay:
        run_overlay(args.interval)
    elif args.watch:
        try:
            while True:
                sys.stdout.write('\033[2J\033[H')  # Clear screen and move cursor to top
                print(get_stats())
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("\nExiting...")
    else:
        print(get_stats())

if __name__ == "__main__":
    main()