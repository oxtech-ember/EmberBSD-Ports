# OpenThread Border Router source probe

Use the [Ports recipe](../../pkgsrc/net/ot-br-posix/) for the current target package.
The [source manifest](sources/) fixes the inputs for this standalone check.

For the installed agent, use the [network test](openthread/README.md).
The standalone script pins the OTBR release and its exact recursive
OpenThread, cpp-httplib, MbedTLS and MbedTLS-framework revisions in
[sources/otbr.tsv](sources/otbr.tsv). MbedTLS is the upstream-selected 3.6.5
LTS source. Existing copyright and license files remain in every subtree.

```sh
sh configure-otbr.sh /absolute/new-otbr-work \
    /absolute/shared-mqtt-dependencies /absolute/archive-cache
```

The source probe requires NetBSD, GCC 16.2, CMake, Ninja,
pkg-config, readline and Curses development files. The second argument is
the shared candidate prefix containing cJSON 1.7.19 from the
[cJSON recipe](../../pkgsrc/textproc/cJSON/). The version check rejects a
missing or mismatched cJSON library.

## Profile

The standalone profile uses RCP mode and the REST interface consumed by Home
Assistant's OTBR integration. It enables border routing, backbone routing,
TREL and NAT64 with OpenThread mDNS. The optional D-Bus API and legacy web
interface are disabled. The REST client does not require Protobuf.

[`otbr-netbsd-curses.patch`](patches/otbr-netbsd-curses.patch) selects NetBSD's
standard Curses libraries for readline. Upstream otherwise looks specifically
for a library named `ncurses`, despite the base system providing Curses.
No readline functionality is removed and no additional curses variant is
installed for this application. The local patch is not submitted upstream.

[`otbr-netbsd-infra.patch`](patches/otbr-netbsd-infra.patch) replaces the
unavailable Apple `IPV6_BOUND_IF` with NetBSD's RFC 3542 `IPV6_PKTINFO`.
One helper serves socket creation and interface rebinding. The existing
receive path still rejects a different incoming interface, a hop limit other
than 255 or a non-link-local source.

The pinned OpenThread POSIX implementation includes NetBSD TUN and routing
socket code used by RCP. The test does not exercise the NCP interface.

## Check the infrastructure socket

Use the prepared OpenThread sources. The wrapper opens a socket and
reports errors. The kernel handles the socket options on `lo0`.

```sh
sh test-otbr-infra.sh /absolute/prepared-otbr/source/third_party/openthread/repo \
    /absolute/new-socket-check
# As root, only for a raw ICMPv6 socket. This sends no packets.
/absolute/new-socket-check/test-otbr-infra
```

The check leaves interfaces, routes and firewall rules unchanged.
Use two Thread nodes and a real radio to verify forwarding and discovery.
Check the ingress policy before you connect an external network.
