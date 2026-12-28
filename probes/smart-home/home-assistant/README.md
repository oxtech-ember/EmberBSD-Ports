# Test the installed Home Assistant Core package

Install Home Assistant and Mosquitto in an isolated guest.
Copy `test-ha.sh` and `ha_probe.py` to the same readable directory.
Leave TCP ports 8123 and 18883 free on the loopback interface.

```sh
su -m nobody -c '/bin/sh /path/to/home-assistant/test-ha.sh'
```

The script uses a temporary configuration and an ephemeral user.
It starts the installed service on the loopback interface.
The checks cover the initial setup page, authentication and an event automation.
After a restart, the script uses the original session to read the API.
It checks the saved event state in the SQLite recorder after shutdown.

The MQTT check uses a temporary broker on the loopback interface.
It sets up the integration through the local API.
The test fails if the broker cannot start or the message does not arrive.
The script removes its temporary directory on exit.

For a local installation, make a writable configuration directory for the
service account. Run `hass -c /path/to/config` as that account.
Open `http://127.0.0.1:8123/` on the same machine.
Use the HTTP integration settings to select a different listening address.
Install dependencies from Ports before enabling additional integrations.

## Check JSON decoding separately

Install the meteorjson package for the target Python interpreter.
Run the [decoder test](test-meteorjson.py) with that interpreter.

```sh
/usr/pkg/bin/python3.15 -IB test-meteorjson.py
```

The test checks the types and values of escaped and plain strings, numbers,
booleans, arrays and nested Home Assistant responses.
