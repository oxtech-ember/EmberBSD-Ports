# Kodi 21.3 for EmberBSD

The recipe uses the official Kodi 21.3 Omega source archive and the BSD POSIX
platform adaptation in this overlay. It selects the X11 renderer and uses the
shared pkgsrc stack for codecs, text rendering, metadata, XML, SQLite and
other libraries.

Python support is disabled. Kodi's `ENABLE_PYTHON` option excludes the SWIG
binding subtree, so the host Groovy/Java generator and its three extra
archives are not needed. The built-in Kodi interface and media playback stay
enabled; Python add-ons are unavailable in this package configuration.

Kodi's DVD modules build their bundled libraries unconditionally unless they
find imported targets. The external DVD patch resolves the shared libdvdread
and libdvdnav packages first and fails configure if either is missing. It
does not download or build private copies. Optical-media support and DVD CSS
are disabled because this platform has no optical backend and CSS is not
needed for ordinary media playback.

The host FlatBuffers `flatc` comes from `devel/flatbuffers/host-flatc.mk` and
is searched under the native tool prefix. CMake, Autoreconf, gmake and pkg-config
are selected from pkgsrc tools. No build or install manifest has been run;
Kodi's PLIST must come from the actual stage.

The shared dependency recipes added alongside Kodi are `devel/libcrossguid`,
`devel/fstrcmp`, `multimedia/libdvdread` and `multimedia/libdvdnav`.
