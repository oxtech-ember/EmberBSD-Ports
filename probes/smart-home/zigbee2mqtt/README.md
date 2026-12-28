# Test Zigbee2MQTT on EmberBSD

Install the target packages for Zigbee2MQTT, Mosquitto and Python.
Use a guest with a mounted ptyfs and a working loopback interface.
Run the test as an unprivileged user with the standard package prefix.

```sh
su -m nobody -c '/bin/sh /path/to/zigbee2mqtt/run.sh'
```

The test starts a temporary MQTT broker on the IPv4 loopback interface.
It publishes and receives a QoS 1 message with the installed MQTT client.
It also checks Unix datagrams and the serial port list.
It starts the installed CLI, checks the onboarding page and API, and stops
the process. Python creates a pseudo-terminal for two-way serial data.
The test supplies data immediately and after the reader waits for an event.
The reply must arrive before the Node.js read timeout can wake the event loop.

Require all checks for acceptance. No step opens a physical serial device or pairs a Zigbee device.
The script removes successful test data and reports the path on failure.
