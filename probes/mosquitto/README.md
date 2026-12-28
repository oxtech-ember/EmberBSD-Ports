# Check the installed MQTT broker

Install [net/mosquitto](../../pkgsrc/net/mosquitto/) from Ports. The package
includes the broker, command-line clients, an example configuration and the
rc.d script. It uses [cJSON](../../pkgsrc/textproc/cJSON/) and SQLite from Ports.

On a disposable EmberBSD system, select `PKG_RCD_SCRIPTS=YES` when you
install the package. If the service script is absent, install it as root.

```sh
install -m 555 /usr/pkg/share/examples/rc.d/mosquitto /etc/rc.d/mosquitto
```

## Test the clients and broker

Run the scripts in this directory. Use a new working directory for each run.
An unprivileged user can run these tests.

```sh
sh test.sh /usr/pkg /tmp/mqtt-client
sh test-stopped-process.sh /tmp/mqtt-process
```

The first test checks MQTT 3.1.1 and 5, QoS 0 through 2, authentication,
ACL rejection, TLS certificate verification, retained messages and persistence
across a restart. The second test checks that a live broker PID fails the
stop check.

## Check the service in a disposable VM

Use a fresh installation with the default configuration and a stopped service.
The following check temporarily replaces the configuration in
`/usr/pkg/etc/mosquitto.conf`. Run it as root. It checks start, status,
restart, persistence and stop. It restores the configuration and its mode.

```sh
sh test-rc-service.sh /usr/pkg /etc/rc.d/mosquitto /tmp/mqtt-rc
```

Set `mosquitto=YES` in `/etc/rc.conf`. Boot the VM again with the standard
`/etc/rc`. Check the service before any manual start.

```sh
/etc/rc.d/mosquitto status
ps -o user= -p "$(cat /var/run/mosquitto/mosquitto.pid)"
mosquitto_pub -h 127.0.0.1 -t emberbsd/start -r -m ready
mosquitto_sub -h 127.0.0.1 -t emberbsd/start -C 1 -W 5
mosquitto_pub -h 127.0.0.1 -t emberbsd/start -r -n
```

Expect the service account `mosquitto` and the message `ready`. The default
listener accepts local connections. Configure authentication and TLS before
you enable network access.
