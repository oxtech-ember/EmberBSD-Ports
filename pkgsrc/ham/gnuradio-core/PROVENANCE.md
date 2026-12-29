# GNU Radio package overlay

This overlay is based on the current NetBSD pkgsrc split recipes for GNU Radio
3.10.12.0: `ham/gnuradio-core`, `ham/gnuradio-digital`, and
`ham/gnuradio-channels`. The recipes and 48 upstream core patch files preserve
their pkgsrc `$NetBSD` identifiers.

The EmberBSD profile enables runtime, analog, blocks, FFT, filter, digital and
channels as C++ libraries. It explicitly disables Python bindings, Companion,
Qt/GTK GUI, audio, controlport, examples and tests. Python remains a host-only
build tool for Mako generators; the target package has no Python runtime
dependency. FFTW, VOLK, Boost, GMP, spdlog/fmt and libunwind are shared Ports
dependencies.

The core recipe bumps PKGREVISION 21 to 22, digital/channels 19 to 20. The
NetBSD runtime patch disables precompiled headers. An EmberBSD patch adds a
private runtime dependency on NetBSD `librt` for `shm_open` and `shm_unlink`.
The C++ digital/channel consumer is `examples/robotics/gnuradio-channel`;
physical SDR drivers and hardware acceptance remain separate.
