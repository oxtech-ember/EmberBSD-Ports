# Check the installed SentencePiece libraries

Install `textproc/py-sentencepiece` on the target. The Python extension uses
the shared processor and trainer from `textproc/sentencepiece`. The trainer
uses the installed libsais library. Darts-clone supplies a header at build
time. The two packages use the same source archive and Protobuf provider.

Run as a regular user with the Python version of the installed package.

```sh
LD_BIND_NOW=1 python3.15 -I -B probes/sentencepiece/test-installed.py
```

The test trains a small BPE model in memory. It checks that batch decoding
restores the three original strings. It needs no model file or network.
