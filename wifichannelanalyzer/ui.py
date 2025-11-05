# ui.py
import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import time
from scanner import scan_wifi
from dsp import compute_channel_energy

REFRESH_INTERVAL = 3000  # milliseconds (3 sec)

class WifiAnalyzerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📶 Wi-Fi Channel Signal Analyzer")
        self.root.geometry("900x700")
        self.root.configure(bg="#0d0d0d")

        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(9,6), facecolor="#0d0d0d")
        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.get_tk_widget().pack(pady=20)

        self.status_label = tk.Label(root, text="Initializing...", fg="white", bg="#0d0d0d", font=("Segoe UI", 12))
        self.status_label.pack()

        self.update_plot()

    def update_plot(self):
        samples = scan_wifi()
        if not samples:
            self.status_label.config(text="No networks detected. Retrying...")
            self.root.after(REFRESH_INTERVAL, self.update_plot)
            return

        stats = compute_channel_energy(samples)
        freqs = sorted(stats.keys())
        counts = [stats[f]['count'] for f in freqs]
        mean_rssi = [stats[f]['mean_rssi'] for f in freqs]

        least_crowded = freqs[np.argmin(counts)]

        # --- Plot 1: Occupancy ---
        self.ax1.clear()
        self.ax1.bar(freqs, counts, color='skyblue')
        self.ax1.set_title("Channel Occupancy (# of Networks)", color="white")
        self.ax1.set_xlabel("Frequency (MHz)", color="white")
        self.ax1.set_ylabel("Count", color="white")
        self.ax1.tick_params(colors="white")
        self.ax1.grid(True, color="#333")

        # --- Plot 2: Signal Strength ---
        self.ax2.clear()
        self.ax2.plot(freqs, mean_rssi, "o-", color="lime")
        self.ax2.set_title("Average Signal Strength (dBm)", color="white")
        self.ax2.set_xlabel("Frequency (MHz)", color="white")
        self.ax2.set_ylabel("RSSI", color="white")
        self.ax2.tick_params(colors="white")
        self.ax2.grid(True, color="#333")

        self.fig.tight_layout()
        self.canvas.draw()

        strongest = int(max(mean_rssi))
        self.status_label.config(
            text=f"Least crowded: {least_crowded} MHz | Strongest RSSI: {strongest} dBm"
        )

        # Schedule next update
        self.root.after(REFRESH_INTERVAL, self.update_plot)
