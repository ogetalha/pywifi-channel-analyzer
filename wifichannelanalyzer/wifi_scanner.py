from pywifi import PyWiFi
import time

def scan_wifi():
    """Scans nearby Wi-Fi networks and returns list of (frequency, signal_strength) tuples."""
    wifi = PyWiFi()
    iface = wifi.interfaces()[0]
    iface.scan()
    time.sleep(1)  # Give it a moment to gather results
    results = iface.scan_results()

    samples = [(r.freq, r.signal) for r in results if r.signal != 0]
    return samples
