# Pantheon on EmberBSD

Build the current [Gala](../../pkgsrc/x11/gala/Makefile), [Wingpanel](../../pkgsrc/x11/wingpanel/Makefile) and [Dock](../../pkgsrc/x11/dock/Makefile) recipes from the shared Ports tree.
Their dependency graph selects [Mutter](../../pkgsrc/wm/mutter/Makefile), GTK4 and [Granite](../../pkgsrc/x11/granite/Makefile).
The recipes own the versions and build options. The [export configuration](../../pkgsrc/export.conf) applies the [colord data patch](colord/patches/patch-cross-generated-data) and [client file list](colord/PLIST.daemonless) to the common package.

Each recipe records the upstream source, license, local patches and checksums in its Makefile, patches and distinfo. Use the shared recipes for builds. The older probe directories preserve earlier experiments, including incomplete patch sets for GTK4, Mutter and Wingpanel.

The optional [mutter-tools](../../pkgsrc/wm/mutter-tools/Makefile) package supplies `gdctl` and `gnome-service-client` with their manuals. Its Python D-Bus and GObject bindings are only needed for these clients.
The compositor ships its own manual with the core package. The Wayland configuration enables the native backend without logind and disables Xwayland and remote desktop.

## Cross compilation

Gala and Wingpanel ship Vala bindings for the corresponding Mutter ABI (libmutter-18). Both use the SDK host Vala compiler and Wayland scanner while linking to target libraries.
[Wayland-only builds](../../pkgsrc/x11/gala/patches/patch-wayland-only) follow Mutter’s Xwayland setting. The [Gala](../../pkgsrc/x11/gala/patches/patch-zz-mutter-runpath) and [Wingpanel](../../pkgsrc/x11/wingpanel/patches/patch-zz-mutter-runpath) patches keep the host sysroot out of the installed loader path.

Mutter uses the native GObject Introspection tools with [target type data](../../profiles/common-graphics/cross/gi-dumps/NetBSD-11.0-aarch64) for Mtk, Cogl, Clutter and Meta.
After a change to the type list or provider version, capture the data on the target and verify replay with the [shared GI machinery](../../pkgsrc/devel/gobject-introspection/cross.mk).
Normal builds reuse these files offline.

Dock reads window manager keybindings even when running under another compositor. The [Gala schemas package](../../pkgsrc/x11/gala-schemas/Makefile) installs that data once from the [same source](../../pkgsrc/x11/gala/Makefile.common) as the window manager.
The packages register their settings through the GLib installation hooks.

## Session checks

Use a fresh non-root session with a private D-Bus and runtime directory.
Check for a Wayland output and a client surface before starting the shell.
For an interactive session, check panel menus, shortcuts and input separately.
A virtual output can exercise the compositor and clients. Scanout, hardware input, power management and device access require a separate DRM/KMS check on the board.

Set `CC` to the SDK target Clang driver and `SYSROOT` to its matching target root with the Wayland development package. Build the [test client](wayland-output.c) from this directory.

```sh
"$CC" --sysroot="$SYSROOT" -std=c11 -I"$SYSROOT/usr/pkg/include" \
    -L"$SYSROOT/usr/pkg/lib" -Wl,-rpath,/usr/pkg/lib \
    -Wl,-rpath-link,"$SYSROOT/usr/pkg/lib" wayland-output.c -lwayland-client -o wayland-output
```

Copy the executable and [the session check](wayland.sh) to a guest with the compositor, Wayland libraries, fonts, keyboard data, Mesa and the D-Bus session tools. Run as an unprivileged user.

```sh
sh wayland.sh mutter ./wayland-output
sh wayland.sh gala ./wayland-output
# With Gala, Wingpanel, Dock and gdbus installed
sh wayland.sh pantheon ./wayland-output
```

The client checks the 1280×800 output and commits a Wayland surface. Gala starts Dock and Wingpanel from `io.elementary.desktop.wm.shell`. The Pantheon check queries the Dock launcher list, checks the Wingpanel interface exported by Gala and verifies that both D-Bus names keep the same owners. Keyboard input, panel menus and physical display output need separate checks.
