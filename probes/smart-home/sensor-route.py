# SPDX-License-Identifier: BSD-2-Clause
"""Observe a Domoticz sensor and the action of the Home Assistant MQTT rule."""

import json
import secrets
import subprocess
import sys
import time

from paho.mqtt import client as mqtt


def main(port, device, base, cookies, curl):
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    # Choose a fresh reading, distinct from the inbound MQTT check.
    reading = (250 + secrets.randbelow(50)) / 10
    subscribed = False
    seen = set()

    def subscribe_ack(_client, _data, _mid, codes, _props):
        nonlocal subscribed
        if len(codes) != 2 or any(code.is_failure for code in codes):
            raise RuntimeError("broker rejected the sensor subscriptions")
        subscribed = True

    def message(_client, _data, msg):
        if msg.retain:
            return
        if msg.topic == "domoticz/out":
            data = json.loads(msg.payload)
            if str(data.get("idx")) != device or data.get("name") != "Test virtual sensor":
                return
            value = data["svalue1"]
        else:
            idx, value = msg.payload.decode().split(":", 1)
            if idx != device:
                return
        if float(value) == reading:
            seen.add(msg.topic)

    def wait_for(ready, failure):
        deadline = time.monotonic() + 20
        while not ready():
            if time.monotonic() >= deadline:
                raise RuntimeError(f"{failure}, observed {sorted(seen)}")
            if client.loop(timeout=1) != mqtt.MQTT_ERR_SUCCESS:
                raise RuntimeError("MQTT connection lost")

    client.on_subscribe = subscribe_ack
    client.on_message = message
    client.connect("127.0.0.1", int(port), 60)
    try:
        wait_for(client.is_connected, "broker did not accept the connection")
        client.subscribe([("domoticz/out", 0), ("emberbsd/temperature", 0)])
        wait_for(lambda: subscribed, "broker did not confirm the subscriptions")
        # Only Domoticz and Home Assistant publish. The observer changes the
        # sensor through the authenticated Domoticz API and reads both topics.
        url = f"{base}/json.htm?type=command&param=udevice&idx={int(device)}&nvalue=0&svalue={reading}"
        result = subprocess.check_output([curl, "-fsS", "--cookie", cookies, url], timeout=10)
        if json.loads(result).get("status") != "OK":
            raise RuntimeError("Domoticz rejected the temperature update")
        wait_for(lambda: len(seen) == 2, "missing sensor update or automation action")
        print(f"CHECK-OK-SENSOR-ROUTE idx={device} temperature={reading}", flush=True)
    finally:
        client.disconnect()


if __name__ == "__main__":
    main(*sys.argv[1:])
