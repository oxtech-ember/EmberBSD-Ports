# Kodi on EmberBSD

The X11 build uses the shared FFmpeg, PCRE2, libdvdnav, libdvdread, fstrcmp and
CrossGuid packages. Both TinyXML APIs are required by the Omega source.
The build uses native flatc to generate target bindings. Python add-ons and
encrypted DVD playback are disabled in this configuration.

The package list requires the X11 executable, launch scripts, application
metadata and desktop icons. Dynamic entries are limited to Kodi's own headers,
modules and data. The GBM session and firewalld definitions are omitted.

## FFmpeg compatibility

The FFmpeg API changes come from the [Debian Kodi patch series](https://sources.debian.org/patches/kodi/2:21.3+dfsg-2/)
and [Kodi upstream](https://github.com/xbmc/xbmc/pull/27149), including commits
`c4913a2c601c44b44ce24b7f8decb981adedccdf` and
`4a9f358490ed7fdd7c63e03a16e261ad3863defc`. Original attribution is preserved
in the patches. The final CMake check uses the library versions provided by
the common FFmpeg 9.1 package and allows builds without libpostproc.
