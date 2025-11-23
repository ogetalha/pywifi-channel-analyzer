# ui.py
import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
from collections import defaultdict
from wifi_scanner import scan_wifi
from dsp import compute_channel_energy, find_best_channel, suggest_safe_channel, BLE_CHANNELS
from ble_scanner import scan_ble

REFRESH_INTERVAL = 5000


class WifiBleAnalyzerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📶 Wi-Fi + Bluetooth Coexistence Analyzer")
        self.root.geometry("1000x750")
        self.root.configure(bg="#0d0d0d")

        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(9, 6), facecolor="#0d0d0d")
        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.get_tk_widget().pack(pady=20)

        self.status_label = tk.Label(root, text="Initializing...", fg="white", bg="#0d0d0d", font=("Segoe UI", 12))
        self.status_label.pack()

        self.scan_button = ttk.Button(root, text="🔍 Manual Scan", command=self.manual_scan)
        self.scan_button.pack(pady=5)

        self.ble_enabled = tk.BooleanVar(value=True)
        self.ble_checkbox = ttk.Checkbutton(root, text="Enable BLE Scanning", variable=self.ble_enabled)
        self.ble_checkbox.pack(pady=5)

        self.auto_refresh = True
        self.update_plot()

    def manual_scan(self):
        """Manual scan triggered by button"""
        self.auto_refresh = False  # Stop auto refresh temporarily
        self.update_plot()
        self.root.after(1000, lambda: setattr(self, 'auto_refresh', True))

    def update_plot(self):
        samples = scan_wifi()
        print(f"Total WiFi samples: {len(samples)}")  # Debug

        # Separate 2.4 GHz and 5 GHz networks
        samples_24ghz = [(f, s) for f, s in samples if 2400 <= f <= 2500]
        samples_5ghz = [(f, s) for f, s in samples if 5000 <= f <= 6000]

        print(f"2.4 GHz samples: {len(samples_24ghz)}, 5 GHz samples: {len(samples_5ghz)}")  # Debug

        # Only analyze 2.4 GHz for coexistence with BLE
        wifi_stats = compute_channel_energy(samples_24ghz)
        best_wifi, _ = find_best_channel(wifi_stats)
        safe_wifi = suggest_safe_channel(wifi_stats)

        freqs = sorted(wifi_stats.keys())
        counts = [wifi_stats[f]['count'] for f in freqs]
        mean_rssi = [wifi_stats[f]['mean_rssi'] for f in freqs]

        # BLE scanning with error handling
        ble_devices = []
        if self.ble_enabled.get():
            try:
                self.status_label.config(text="Scanning BLE devices...")
                self.root.update()  # Update UI to show status
                ble_devices = scan_ble(timeout=2)
                print(f"Found {len(ble_devices)} BLE devices")
            except Exception as e:
                print(f"BLE scan failed: {e}")
                ble_devices = []

        ble_rssi = [d["rssi"] for d in ble_devices]

        # Occupancy - Top Graph
        self.ax1.clear()
        if freqs and counts:
            # Draw BLE channels FIRST (so bars appear on top)
            max_count = max(counts) if counts else 5

            # Draw BLE channel lines with a label for legend
            ble_line = None
            for i, b in enumerate(BLE_CHANNELS):
                line = self.ax1.axvline(b, color='magenta', linestyle='--', alpha=0.7, linewidth=2.5, zorder=1)
                if i == 0:  # Save first line for legend
                    ble_line = line

            # Draw WiFi bars on top with some transparency
            wifi_bars = self.ax1.bar(freqs, counts, width=15, color='skyblue', alpha=0.85,
                                     label='Wi-Fi Networks', edgecolor='white', linewidth=0.5, zorder=2)

            # Add BLE labels at the top, outside the plot area
            for b in BLE_CHANNELS:
                self.ax1.text(b, max_count * 1.15, f"BLE\n{b}MHz",
                              color='magenta', fontsize=9, ha='center',
                              weight='bold', bbox=dict(boxstyle='round,pad=0.3',
                                                       facecolor='black', edgecolor='magenta', alpha=0.8))

            self.ax1.set_xlim(2400, 2500)
            self.ax1.set_ylim(0, max_count * 1.35)  # Extra space for labels

            # Create custom legend with both WiFi and BLE
            from matplotlib.patches import Patch
            from matplotlib.lines import Line2D
            legend_elements = [
                Patch(facecolor='skyblue', edgecolor='white', label='Wi-Fi Networks'),
                Line2D([0], [0], color='magenta', linestyle='--', linewidth=2.5, label='BLE Channels')
            ]
            self.ax1.legend(handles=legend_elements, facecolor="#1e1e1e",
                            labelcolor='white', loc='lower right', framealpha=0.9)
        else:
            self.ax1.text(2450, 2.5, "No 2.4 GHz networks detected",
                          color='white', ha='center', fontsize=12)
            self.ax1.set_xlim(2400, 2500)
            self.ax1.set_ylim(0, 5)

        self.ax1.set_title("2.4 GHz Channel Occupancy (# of Networks)", color="white", fontsize=12, pad=15)
        self.ax1.set_xlabel("Frequency (MHz)", color="white")
        self.ax1.set_ylabel("Wi-Fi Count", color="white")
        self.ax1.tick_params(colors="white")
        self.ax1.grid(True, color="#333", alpha=0.3, zorder=0)
        self.ax1.set_facecolor("#0d0d0d")

        # Signal Strength - Bottom Graph
        self.ax2.clear()
        if freqs and mean_rssi:
            wifi_line = self.ax2.plot(freqs, mean_rssi, "o-", color="lime", label="Wi-Fi RSSI",
                                      markersize=8, linewidth=2, zorder=2)

            ble_scatter = None
            if ble_devices:
                # Spread BLE devices across the 2.4 GHz band for visualization
                ble_freqs = np.random.uniform(2400, 2483.5, len(ble_devices))
                ble_scatter = self.ax2.scatter(ble_freqs, ble_rssi, color='magenta', alpha=0.8,
                                               s=150, label=f'BLE devices ({len(ble_devices)})',
                                               edgecolors='white', linewidths=1.5, zorder=3)

            # Add subtle BLE channel markers
            y_min, y_max = self.ax2.get_ylim()
            for b in BLE_CHANNELS:
                self.ax2.axvline(b, color='magenta', linestyle=':', alpha=0.3, linewidth=1.5, zorder=1)

            self.ax2.set_xlim(2400, 2500)
        else:
            self.ax2.text(2450, -70, "No signal data available",
                          color='white', ha='center', fontsize=12)
            self.ax2.set_xlim(2400, 2500)
            self.ax2.set_ylim(-100, -50)

        self.ax2.set_title("Average Signal Strength (dBm)", color="white", fontsize=12)
        self.ax2.set_xlabel("Frequency (MHz)", color="white")
        self.ax2.set_ylabel("RSSI (dBm)", color="white")
        self.ax2.tick_params(colors="white")
        self.ax2.grid(True, color="#333", alpha=0.3, zorder=0)
        self.ax2.legend(facecolor="#1e1e1e", labelcolor='white', loc='lower right', framealpha=0.9)
        self.ax2.set_facecolor("#0d0d0d")

        self.fig.tight_layout()
        self.canvas.draw()

        # Status message
        if best_wifi and safe_wifi:
            msg = f"Best Wi-Fi: {best_wifi:.1f} MHz | Safe from BLE: {safe_wifi:.1f} MHz"
        else:
            msg = "Scanning for networks..."

        if ble_devices:
            msg += f" | BLE devices: {len(ble_devices)}"

        self.status_label.config(text=msg)

        # Schedule next update only if auto refresh is enabled
        if self.auto_refresh:
            self.root.after(REFRESH_INTERVAL, self.update_plot)