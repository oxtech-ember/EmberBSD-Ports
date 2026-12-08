# Source provenance

This recipe pins the generated PCI ID snapshot at version `2026.12.08` to
upstream commit `27291dfc39398af90e6b7f6283855abb3e946f6a`. The immutable
GitHub source archive has SHA256
`11d597ceb5c1d0c1b44b1ca5da978c74dbf8198e214bb5568481a4832b5da5a6`.

The [PCI ID Repository](https://pci-ids.ucw.cz/) generates daily snapshots and
allows distribution under GPL version 2 or later or the 3-clause BSD license.
The [pciutils/pciids repository](https://github.com/pciutils/pciids) records
these generated snapshots. This package installs the upstream `pci.ids` file
without editing its data. `files/SOURCE` records the source notice next to the
recipe.
