# Persistent Plasma session package

This no-build package installs the canonical Plasma service. It is part of
the Plasma toolkit selection. It does not add a desktop to the base system or
the embedded dependency profiles.

The normal pkgsrc export includes the recipe. Use the current common cross
configuration. Build dependencies on the development host.

```sh
# Provide a verified source-data export at /absolute/new-pkgsrc. See the root README.
cd /absolute/new-pkgsrc/sysutils/ember-plasma-session
bmake MAKECONF=/absolute/common-cross.mk.conf package
```

The recipe has no distfile or compiler step. Its `files/` directory holds the
canonical supervisor and rc.d script. The package installs these exact bytes.
It requires the shared Plasma, Perl and corrected Qt runtime providers. It
requires ConsoleKit2 and the standard `/usr/pkg` prefix used by those service sources.

Install the package and its dependency closure with normal package scripts:

```sh
PKG_RCD_SCRIPTS=yes pkg_add /absolute/ember-plasma-session-1.0nb2.tgz
```

The explicit environment setting installs the standard rc.d files through
pkgsrc's generated hooks. It does not start Plasma or edit `rc.conf`.
If D-Bus or Xwayland was already installed without its rc.d file, reinstall
that exact installed package from its archive with `PKG_RCD_SCRIPTS=yes
pkg_add -U /absolute/package.tgz`. Do not copy service files manually.
The `dbus` and `x11_runtime` rc.d providers must be installed before startup.

Set these values in `/etc/rc.conf` and select an existing ordinary account:

```sh
devpubd=NO
ndevd=YES
dbus=YES
ember_plasma=YES
ember_plasma_user=desktopuser
```

Use `ndevd` instead of `devpubd`. drvctl(4) gives device events to one reader
only. `ndevd` runs the same `/libexec/devpubd-hooks` scripts and forwards the
events to libudev clients such as KWin. Without it, Plasma finds only the input
devices that are present when the session starts. The `libudev-bsd` dependency
supplies `ndevd`. Its rc.d script also needs `PKG_RCD_SCRIPTS=yes`.

The package installs `/usr/pkg/etc/xdg/kwinrc`. It turns off the blur, which is too
slow for a small GPU, and lets KWin start Fcitx. The user settings have priority.

The package installs `/usr/pkg/etc/xdg/kded5rc`. It keeps the yearly "Donate to
KDE" notification off. kded6 reads this file name. A user turns the notification
on again with these lines in `~/.config/kded5rc`:

```ini
[Module-donationmessage]
autoload=true
```

A package update keeps a `kded5rc` file that already exists and is different.

The session depends on `plasma6-kscreen` for the display settings and the Meta+P
chooser. It also depends on `emberbsd-plasma-defaults`, which selects the
EmberBSD wallpaper for each screen. You can install that package without the
session.

The default is `ember_plasma=NO`. The package creates no account and changes
no device permissions. Automatic login is intentional for the selected
account. [The service contract](../../../probes/plasma-mobile/toolkit/service/README.md) describes startup,
ownership, stop behavior and the separate hardware boundary.
