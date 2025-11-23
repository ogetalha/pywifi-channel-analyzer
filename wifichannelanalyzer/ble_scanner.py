# ble_scanner.py
import asyncio
import threading
from bleak import BleakScanner


def _scan_ble_thread(timeout: float, results_container: list, error_container: list):
    """Asynchronously scans for BLE devices."""
    try:
        async def run_scan():
            devices = await BleakScanner.discover(timeout=timeout, return_adv=True)
            for address, (device, adv_data) in devices.items():
                results_container.append({
                    "name": device.name or "Unknown",
                    "address": address,
                    "rssi": adv_data.rssi
                })

        # Create a new event loop for this thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(run_scan())
        loop.close()
    except Exception as e:
        error_container.append(str(e))


def scan_ble(timeout: float = 3.0):
    """
    Synchronous wrapper for BLE scanning with proper timeout.
    Returns list of BLE devices or empty list on error.
    """
    results = []
    errors = []
    t = threading.Thread(target=_scan_ble_thread, args=(timeout, results, errors), daemon=True)
    t.start()
    t.join(timeout + 1.0)

    if t.is_alive():
        print("BLE scan timed out")
        return []

    if errors:
        print(f"BLE scan error: {errors[0]}")
        return []

    return results