# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Run an installed openTPU model on the CPU without a board or a download."""
import numpy as np

from opentpu import Config, reference
from opentpu.kernels import mlp
from opentpu.runtime import Input, Output, Weight, launch


def main():
    # Use the quantization tolerance from openTPU tests/test_kernels.py.
    rng = np.random.default_rng(17)
    hidden, expanded = 128, 256
    x = rng.standard_normal((4, hidden), dtype=np.float32)
    scale = np.ones(hidden, dtype=np.float32)

    def matrix(n, m):
        return rng.standard_normal((n, m), dtype=np.float32) / np.float32(m**0.5)

    gate = matrix(expanded, hidden)
    up = matrix(expanded, hidden)
    down = matrix(hidden, expanded)
    expected = reference.mlp(x, scale, gate, up, down, 1e-6)
    for slices in (1, 2):
        result = launch(mlp, Config(S=slices), h=Input(x), gamma=Input(scale),
                        w_gate=Weight(gate, 0), w_up=Weight(up, 0),
                        w_down=Weight(down, 0), out=Output(x.shape), eps=1e-6)
        got = result.outputs["out"]
        error = np.linalg.norm(got - expected) / np.linalg.norm(expected)
        if got.shape != expected.shape or not error < 0.02:
            raise ValueError(f"unexpected MLP result for {slices} slices: {error}")
        print(f"CHECK-MLP slices={slices} relative-error={error:.6f}", flush=True)


if __name__ == "__main__":
    main()
