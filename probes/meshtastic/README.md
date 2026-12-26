# Test the Meshtastic client

Install `comms/py-meshtastic`. As a regular user, run
`python3.15 -I -B test-installed.py` on the target.

The check uses the installed CLI, decodes text and position packets and
formats the node table. It checks serial and TCP imports and the diagnostic
for unavailable Bluetooth support. It opens no port or network connection.
Test radio delivery and reconnect behavior with a pair of devices.
