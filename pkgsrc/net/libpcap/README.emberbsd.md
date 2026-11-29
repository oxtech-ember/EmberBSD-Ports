# Common libpcap

The shared Ports recipe selects stable libpcap 1.11.1. Upstream released it
on 2026-11-24 and maintains the 1.11 series. [Upstream release index](https://www.tcpdump.org/#latest-releases).

The package and native OS integration share the portability patches.
EmberBSD supplies the BPF headers and ABI. The libtool build retains ELF
SONAME 1 from the stable 1.10.7 package.

The earlier EmberBSD 1.11.0 testing package used SONAME 0. Replace that
package and rebuild its binary consumers. The buildlink minimum selects the
stable 1.11.1 API and ABI for subsequent builds.
