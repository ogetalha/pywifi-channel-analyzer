# dsp.py
import numpy as np
from collections import defaultdict


def compute_channel_energy(samples):

    channels = defaultdict(list)
    for freq, signal in samples:
        channels[freq].append(signal)

    stats = {}
    for freq, signals in channels.items():
        arr = np.array(signals)
        mean_rssi = np.mean(arr)
        energy = np.mean(arr ** 2)
        variance = np.var(arr)
        count = len(signals)
        interference_score = (count * 2) + (abs(mean_rssi) / 10)

        stats[freq] = {
            'mean_rssi': mean_rssi,
            'energy': energy,
            'variance': variance,
            'count': len(signals),
            'score': interference_score
        }
    return stats

def find_best_channel(stats):
    if not stats:
        return None, {}
    best_freq = min(stats, key=lambda f: stats[f]["score"])
    return best_freq, stats[best_freq]

BLE_CHANNELS = [2402, 2426, 2480]  # MHz for advertising channels

def suggest_safe_channel(wifi_stats):
    """
    Suggests Wi-Fi frequency least impacted by BLE advertising channels.
    Lower score → cleaner channel.
    """
    if not wifi_stats:
        return None
    scores = {}
    for f, data in wifi_stats.items():
        dist_ble = min(abs(f - b) for b in BLE_CHANNELS)
        # Favor channels far from BLE centers and with low occupancy
        scores[f] = data['score'] - (dist_ble / 10)
    best = min(scores, key=scores.get)
    return best

