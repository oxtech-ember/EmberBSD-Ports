# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Let a source-owner test treat a small fixture tree as the export stage."""
from pathlib import Path
from unittest.mock import patch


def fixture_stage(owner):
    """Patch `owner` so that any selected --pkgsrc-export is its own pkgsrc tree."""
    real = owner.identity_module

    def module():
        selector = real()
        selector.shared_export = lambda path, *args: Path(path)
        return selector
    return patch.object(owner, 'identity_module', side_effect=module)
