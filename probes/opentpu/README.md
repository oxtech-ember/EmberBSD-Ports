# Test the installed openTPU simulator

Install `local-ai/py-opentpu` on the target. Run this test as a regular user
from the directory that contains the script.

```sh
python3.15 -I -B test-installed.py
```

The test sends the same deterministic input to the reference MLP and the
simulator with one and two slices. It fails on a shape mismatch or a relative
error of 0.02 or more. It uses the tolerance in upstream
`tests/test_kernels.py`. The test needs no network or accelerator.
RTL and device tests require separate hardware or simulation tools.
