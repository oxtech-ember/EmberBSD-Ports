# ndevd client handling

`ndevd` sends device events to `libudev-bsd` clients. Release 25.12.09 never
reads its client sockets. It removes a client only when a send fails.

- Closed connections stay open until the next device event. At 50 clients the
  daemon rejects every new client.
- `libudev-bsd` reconnects at once after the rejection. The daemon and the
  client then use the processor without a pause.
- A send to a client that does not read can block all notifications.

The local patch
[ndevd-client-disconnect.patch](patches/ndevd-client-disconnect.patch) watches
the client sockets, sends without blocking and sets close-on-exec.
It is not submitted upstream. The upstream `master` branch at `bea71401`
has no client reads.

A client process that forks without `exec` shares its socket with the child.
The daemon sees no end of file while the child lives. It drops that client
when the socket buffer is full.

## Check

Run [ndevd-clients-vm.sh](tests/ndevd-clients-vm.sh) in an EmberBSD/amd64 host
with QEMU. The script header lists the build commands. The test makes 200
connections, checks the daemon descriptors and processor time, and checks event
delivery with `vnd(4)` attach and detach events.

The patched daemon passes all checks on EmberBSD/amd64 11.2. The unpatched
daemon fails seven. The check does not cover aarch64 or a desktop session.
