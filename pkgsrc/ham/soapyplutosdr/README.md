# SoapyPlutoSDR

This recipe pins upstream tag `soapy-plutosdr-0.2.4`, commit
`0046115838a3` (2026-10-20). The release adds stream teardown and RX buffer
fixes. It builds against the current upstream pkgsrc `ham/soapy-sdr` 0.9.0
provider and the shared EmberBSD libiio 1.0.0 and libad9361-iio 0.3 packages.

The Soapy Pluto source still uses libiio ABI 0. The Makefile selects the
official compatibility header and `libiio.so.0` from libiio 1.0.0. It does
not add a second libiio runtime. The existing libiio recipe already installs
both compatibility files and declares the 1.0.0 provider; no libiio recipe
change is required for this consumer.

## Local adaptations

`patch-pluto-explicit-context` derives from the EmberBSD patch authored by
Denis Smolev in Ports commit `4adad6c81`, with AI assistance. It is updated
for upstream 0.2.4. The release already closes remaining streams during
device teardown, so this patch leaves that upstream fix intact. It retains
the project changes for explicit endpoint selection, per-device IIO context
ownership, and reporting non-timeout IIO read failures as stream errors.
The patch is local and has not been submitted upstream.

`patch-require-ad9361` makes the hardware library mandatory at configuration.
The plugin is a receiver and needs the package's AD9361 support in the
standard EmberBSD graph. Both patches preserve upstream copyright and the
upstream LGPL-2.1 license.

`distinfo` pins the upstream archive and local patches. The module install
path follows SoapySDR ABI 0.9. No software-only or host configuration proves
that a Pluto SDR is attached or that RF behavior is accepted.
