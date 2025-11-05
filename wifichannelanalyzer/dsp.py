# dsp.py
import numpy as np
from collections import defaultdict


def compute_channel_energy(samples):
    """
    Takes (freq, signal) tuples and returns per-channel DSP stats.
    Energy = mean(RSSI^2) as a proxy for signal power.
    """
    channels = defaultdict(list)
    for freq, signal in samples:
        channels[freq].append(signal)

    stats = {}
    for ch, signals in channels.items():
        arr = np.array(signals)
        mean_rssi = np.mean(arr)
        energy = np.mean(arr ** 2)
        variance = np.var(arr)
        stats[ch] = {
            'mean_rssi': mean_rssi,
            'energy': energy,
            'variance': variance,
            'count': len(signals)
        }
    return stats
