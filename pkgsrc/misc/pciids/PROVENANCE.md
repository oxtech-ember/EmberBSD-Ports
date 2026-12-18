# Source provenance

This recipe pins the generated PCI ID snapshot at version `2026.12.18` to
upstream commit `623ee2b88f3009fa970de859611a504b021effaf`. The immutable
GitHub source archive has SHA256
`fea4ba433e7f1ddee2099479b23352a7e4f3e1a14aa7a3c7fd3b35ea0622d11d`.

The [PCI ID Repository](https://pci-ids.ucw.cz/) generates daily snapshots and
allows distribution under GPL version 2 or later or the 3-clause BSD license.
The [pciutils/pciids repository](https://github.com/pciutils/pciids) records
these generated snapshots. This package installs the upstream `pci.ids` file
without editing its data. `files/SOURCE` records the source notice next to the
recipe.
