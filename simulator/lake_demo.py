"""
MED-AI Lake-side sensor node simulator.
Sends one synthetic reading every 5 seconds to the FastAPI ingestion endpoint.
These values are generated for demonstration and are NOT real lake measurements.
"""
import os, time, random, requests
from datetime import datetime, timezone

API = os.getenv("MEDAI_API", "http://127.0.0.1:8000")
DEVICE_ID = os.getenv("MEDAI_DEVICE_ID", "MEDAI-ESP32-LAKE-01")
DEVICE_KEY = os.getenv("MEDAI_DEVICE_KEY", "")
SITE_ID = "RJ-JPR-LAKE-01"
SITE_NAME = "Demo Lake Sampling Point, Jaipur"
# Example coordinates only; replace with the actual site GPS during field work.
LAT, LON = 26.9124, 75.7873

def reading(i):
    # A repeatable, slightly varying synthetic sensor stream.
    ph = round(7.25 + random.uniform(-0.35, 0.35), 2)
    tds = round(310 + random.uniform(-45, 75), 1)
    turbidity = round(1.2 + random.uniform(0, 1.8), 2)
    temperature = round(26 + random.uniform(-1.5, 2.5), 1)
    dissolved_oxygen = round(6.8 + random.uniform(-0.8, 0.9), 1)
    chlorine = round(0.25 + random.uniform(-0.08, 0.12), 2)
    # Periodically inject an illustrative event to demonstrate alert workflow.
    if i % 8 == 5:
        turbidity = round(random.uniform(6.0, 8.0), 2)
    if i % 11 == 7:
        ph = 9.0
    return {
        "device_id": DEVICE_ID, "site_id": SITE_ID, "site_name": SITE_NAME,
        "sampled_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "latitude": LAT, "longitude": LON, "ph": ph, "tds": tds,
        "turbidity": turbidity, "temperature": temperature,
        "dissolved_oxygen": dissolved_oxygen, "chlorine": chlorine,
        "source": "SIMULATOR", "notes": "SYNTHETIC LAKE DEMO STREAM - not a real measurement"
    }

def main():
    print(f"Sending synthetic telemetry to {API}/api/telemetry")
    print("Stop with Ctrl+C. Values are not real measurements.")
    i = 0
    while True:
        payload = reading(i)
        headers = {"X-Device-Key": DEVICE_KEY} if DEVICE_KEY else {}
        try:
            response = requests.post(API + "/api/telemetry", json=payload, headers=headers, timeout=8)
            response.raise_for_status()
            body = response.json()
            sample = body["sample"]
            print(f"#{sample['id']} | pH {sample['ph']} | TDS {sample['tds']} | "
                  f"Turbidity {sample['turbidity']} | {sample['status']} | WQI* {sample['score']}")
        except requests.RequestException as exc:
            print("Send failed:", exc)
        i += 1
        time.sleep(5)

if __name__ == "__main__":
    main()
