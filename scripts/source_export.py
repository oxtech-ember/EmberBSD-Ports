# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""The pkgsrc tree that a shared source producer reads.

A producer never exports pkgsrc for itself. It reads the tree of the shared
export stage that `scripts/pkgsrc-export-stage.py prepare` published and that
the caller selected with `--pkgsrc-export`.
"""


def require_stage(tree, label):
    """Return the selected stage tree, or refuse when the caller gave none."""
    if tree is None:
        raise ValueError(f'{label} reads the pkgsrc tree of a shared export stage: select --pkgsrc-export')
    return tree
