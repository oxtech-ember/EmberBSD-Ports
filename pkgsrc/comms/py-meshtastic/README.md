# Meshtastic Python CLI

This package uses the PyPI source distribution for Meshtastic Python 2.7.11.
The selected SDK Python is 3.15.3. The PyPI metadata excludes Python 3.15, so
`patch-pyproject.toml` extends the metadata to Python 3.15. `compileall` under
the selected interpreter checks the upstream Python sources. The runtime CLI
check must run after package dependencies are available.

The port reuses shared packages for pySerial, protobuf, requests, PyYAML,
packaging, argcomplete, tabulate, and wcwidth. It adds shared recipes only for
PyPubSub, dotmap, print-color, and PyQRCode, which are absent from the selected
pkgsrc export.

Meshtastic 2.7.11 requires `tabulate <0.10`. The source patch selects the
existing shared tabulate 0.10.0 package. The CLI uses the long-standing
`tabulate` call shape; package runtime verification should exercise its
formatted node table.

Upstream lists Bleak as a mandatory dependency, but this package targets
serial and TCP only. The source patch makes the BLE import optional and
reports an explicit CLI error if a user selects BLE. It removes tunnel and
analysis entry points because those optional dependency sets are not part of
this package.

The four added dependency recipes use their current stable PyPI source
releases: PyPubSub 4.0.7, dotmap 1.3.30, print-color 0.4.8, and PyQRCode
1.2.1. Their source archives are recorded in the common distfiles directory;
`distinfo` records BLAKE2s, SHA512, and exact size.
