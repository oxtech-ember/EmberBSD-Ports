# Persistent Plasma service

This opt-in rc.d service starts one automatic session for an existing non-root
account. It starts the standard installed entry:

```sh
/usr/pkg/bin/dbus-run-session -- /usr/pkg/bin/ck-launch-session \
    /usr/bin/env XDG_RUNTIME_DIR=/var/run/ember-plasma/UID/runtime \
    /usr/pkg/bin/startplasma-wayland
```

The session uses the account's real HOME. It has no test controller, fixed
lifetime, automatic logout, or respawn. A normal Plasma logout stops the
service. A failed entry stops the service and retains its exit status.
A successful `start` confirms the supervisor launch. It does not prove that
KWin, Plasma, pixels, input, or a seat are ready. An entry can exit zero even
when one of its services fails. Inspect the session log and the desktop.

## Install and select an account

Install the current common Plasma, Perl and ConsoleKit2 packages. The account
must already have the required device access. The session launcher registers
with ConsoleKit on the system bus. That session provides the standard
authorized administrative lock and unlock interface. This service leaves
account, device and lock policy unchanged. Physical HDMI, input and seat
ownership require separate validation.

Use the optional [service package](../../../../pkgsrc/sysutils/ember-plasma-session/README.md)
from the current pkgsrc export. It installs these exact sources and requires
the corrected common Qt runtime. Install its audited dependency closure with
normal package scripts:

```sh
PKG_RCD_SCRIPTS=yes pkg_add /absolute/ember-plasma-session-1.0nb2.tgz
```

The explicit environment setting installs rc.d files through pkgsrc's hooks.
It does not start Plasma or change `rc.conf`. Existing D-Bus and Xwayland
packages must also have their standard rc.d files installed. The package
instructions describe the normal reinstall route if those files are absent.

Set these values in `/etc/rc.conf`. Replace `desktopuser` with the existing
account. Do not select root.

```sh
devpubd=NO
ndevd=YES
dbus=YES
ember_plasma=YES
ember_plasma_user=desktopuser
```

The [package instructions](../../../../pkgsrc/sysutils/ember-plasma-session/README.md)
explain why Plasma needs `ndevd` to detect input devices.

This setting deliberately starts an unauthenticated automatic session for
that account after the rc.d `LOGIN` marker. Enable it only on a device where
this policy is intended. The service requires the existing `dbus` and
`x11_runtime` rc.d providers. ConsoleKit uses its existing system-bus authorization policy.

```sh
/etc/rc.d/ember_plasma start
/etc/rc.d/ember_plasma status
/etc/rc.d/ember_plasma stop
```

Use `ember_plasma=NO` to disable startup at the next boot. Stop the current
service separately. There is no automatic restart after logout or failure.

## Environment and ownership

The supervisor builds a clean environment from the passwd account. It retains
persistent HOME configuration. It does not inherit DISPLAY, a bus address,
Wayland display, library overrides, graphics overrides, or theme overrides.
The standard Plasma entry selects its own compositor and session behavior.
The service does not prestart KWin or change `KDE_FULL_SESSION`.

The root rc.d entry prepares `/var/run/ember-plasma/UID` with mode 0700 for the
selected user. The nested `runtime` directory is the session's private
`XDG_RUNTIME_DIR`. Existing unsafe directories or metadata cause failure.
The launcher restores the service's private runtime path after ConsoleKit
sets its runtime path. The D-Bus address, ConsoleKit cookie and supervisor
marker remain available to Plasma. The private log is `$HOME/.local/state/ember-plasma/session.log`. Status and
owned-process records remain in the private runtime state. Do not publish
these records or their private session identifiers.

A private lock prevents concurrent starts. Status verifies the supervisor's
UID, birth time and command. Stop writes a generation-specific request; it
never signals a PID read from a file. The supervisor signals only its live,
unreaped child group or processes with two fresh matching UID, birth-time and
private-marker observations. It allows six seconds for TERM. Forced KILL
makes cleanup fail. Cleanup has a 12-second budget and a two-second final
reap budget. The stop caller has a 20-second deadline. Startup has a bounded
ownership handshake and a 30-second parent acknowledgement deadline.

## Host contract

The [package recipe](../../../../pkgsrc/sysutils/ember-plasma-session/files/)
holds the canonical supervisor and rc.d script. The tests read them there.
Run the focused test with Ruby 4 and a new work directory under an existing
parent. Supply an actual EmberBSD `etc/rc.subr`. Use `--rc-shell PATH` if
the host's `/bin/sh` cannot parse that file. An existing POSIX shell such as
`/bin/dash` can run this host check without changing the source.

```sh
ruby host-test.rb --rc-subr /absolute/emberbsd/etc/rc.subr --work /absolute/new-work
```

The test executes the actual supervisor, rc.d account function and command
dispatch through the complete supplied EmberBSD `rc.subr`. It replaces
passwd data, target command paths, and process inventory with explicit host
Perl doubles. It checks clean environment, singleton start, stale and foreign PID
metadata, generation isolation, normal exit, error exit, detached cleanup,
forced cleanup failure, ownership refusal and unsafe paths. A causal mutation
removes the marker predicate and must release a launch that the real predicate
refuses. Removing the extra `status` declaration must reproduce the real
`rc.subr` unknown-directive failure. The old bounded session-test guard remains
unchanged.

These checks do not execute KDE or DRM. They do not prove native `ps`
environment visibility, service boot ordering, or target desktop readiness.
The source and host contract require separate target service acceptance.

## Package contract

After the normal cross staging step, query the recipe's actual dependencies.
Use the staging prefix and work directory reported by that same build:

```sh
bmake MAKECONF=/absolute/common-cross.mk.conf -V '${DEPENDS}' > /absolute/depends.txt
ruby package-contract.rb /absolute/host-pkgtools /absolute/workdir /absolute/stage/usr/pkg /absolute/depends.txt /absolute/new-results
```

The check runs native `pkg_create`, `pkg_add`, `pkg_info` and `pkg_delete`.
Both the package database and installation prefix are absolute private paths.
It uses `-K` and prefix relocation with `-p`. It does not use a destination
root or the host package database. The native data lifecycle suppresses target
hooks with `-I` and `-D`. Synthetic providers check missing dependencies, old
Qt rejection, provider retention, removal and reinstallation.

The check separately executes the actual generated file hook. Only its single
rc.d data record is relocated below the test prefix. It checks disabled
installation by default, explicit activation, repeated installation, removal
and preservation of a locally modified rc.d file. It does not run the service.
The accepted fixture passes 55 native-tool and hook commands with pkgtools
20260227. The local-source validator also passes 15 causal cases. These host
checks do not establish installation on EmberBSD or hardware output.

## Hardware boundary

One CM5 Rev 1.0 on CM5-NANO-B passes the ordinary standard Plasma entry with
the current shared Qt, Mesa and Plasma stack. Native DRM HDMI at 1920x1080
60 Hz and V3D direct rendering are accepted. The default desktop, panel and
five session services become ready. Persistent automatic startup passes a
planned reboot, and an operator confirms the visible HDMI desktop and panel.
Input, seat ownership, VT switching, hotplug and long load remain separate
acceptance boundaries. This result covers the canonical service sources;
the package installation path requires its own lifecycle and target checks.
