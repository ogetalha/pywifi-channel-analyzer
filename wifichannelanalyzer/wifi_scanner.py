import pywifi
import time


def scan_wifi():
    wifi = pywifi.PyWiFi()
    iface = wifi.interfaces()[0]
    iface.scan()
    time.sleep(2)
    results = iface.scan_results()

    samples = []
    for r in results:
        if r.signal != 0 and r.freq is not None:
            freq = r.freq

            # pywifi returns frequency in kHz, convert to MHz
            if freq > 100000:  # It's in kHz (like 2462000)
                freq_mhz = freq / 1000
            elif freq > 1000:  # Already in MHz
                freq_mhz = freq
            elif 1 <= freq <= 14:  # Channel number for 2.4 GHz
                freq_mhz = 2407 + (freq * 5)
            elif freq >= 36:  # Channel number for 5 GHz
                freq_mhz = 5000 + (freq * 5)
            else:
                continue

            samples.append((freq_mhz, r.signal))

    print(f"Collected {len(samples)} WiFi samples")
    return samples