# QEMU TCG: x86 vector loads at the end of a page

QEMU TCG read more memory than the CPU reads for some vector instructions.
A guest then got a page fault that real hardware does not give. The fault
occurs when the memory operand ends at the last byte of a mapping. Qt 6 has
such loads in its AVX2 fill and pixmap code, so guest programs crashed.

The [recipe](../../pkgsrc/emulators/qemu) carries the correction for QEMU
11.2.0. The upstream master branch had the same code on 2026-12-23. The
correction is local, written by Claude (Anthropic).

| Instructions | QEMU read | CPU reads |
|---|---|---|
| `cvtdq2pd`, `vcvtdq2pd` | 16 or 32 bytes | 8 or 16 bytes |
| MMX `punpcklbw`, `punpcklwd`, `punpckldq` | 8 bytes | 4 bytes |
| Scalar FMA3: `vf[n]m{add,sub}{132,213,231}{ss,sd}` | 16 or 32 bytes | 4 or 8 bytes |
| Loads of `vmaskmovps/pd`, `vpmaskmovd/q` | all lanes | enabled lanes |

The SSE `unpcklps` group is not changed. The Intel manual lets a CPU read the
full operand there.

## Run the check

Use an x86_64 EmberBSD or NetBSD host with Clang, LLD and a CPU that has AVX2
and FMA. The user-mode test uses NetBSD signal context macros.

```sh
./run.sh /usr/pkg/bin/qemu-system-x86_64
```

The script first runs the cases on the host CPU. These results are the
reference. It then runs the same cases under TCG in a small Multiboot kernel,
with no guest OS. Each line reports `PASS` or `FAIL`. A correct QEMU gives the
same lines as the CPU and ends with `failed 0`. The script exits
non-zero when a case fails or the guest prints no result.
