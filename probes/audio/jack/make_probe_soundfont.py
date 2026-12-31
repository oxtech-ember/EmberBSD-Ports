#!/usr/bin/env python3
"""Create a tiny original one-preset SF2 fixture for package smoke tests."""
import math
import struct
import sys
from pathlib import Path


def zname(text: str) -> bytes:
    raw = text.encode("ascii")[:19]
    return raw + bytes(20 - len(raw))


def chunk(tag: bytes, payload: bytes) -> bytes:
    body = tag + struct.pack("<I", len(payload)) + payload
    return body + (b"\0" if len(payload) & 1 else b"")


def list_chunk(kind: bytes, *parts: bytes) -> bytes:
    return chunk(b"LIST", kind + b"".join(parts))


def record(fmt: str, *values: int) -> bytes:
    return struct.pack("<" + fmt, *values)


def build(path: Path) -> None:
    rate = 22050
    frames = rate
    # A gentle sine with a short attack and a long fade; entirely generated here.
    samples = []
    for i in range(frames):
        t = i / rate
        attack = min(1.0, t / 0.025)
        release = min(1.0, (frames - i) / (rate * 0.20))
        value = 0.48 * attack * release * math.sin(2 * math.pi * 440 * t)
        samples.append(max(-32768, min(32767, round(value * 32767))))
    smpl = struct.pack("<" + "h" * (frames + 46), *(samples + [0] * 46))

    info = list_chunk(
        b"INFO",
        chunk(b"ifil", record("HH", 2, 1)),
        chunk(b"isng", b"EMU8000\0"),
        chunk(b"INAM", b"EmberBSD generated probe tone\0"),
        chunk(b"ICOP", b"Original test fixture generated for EmberBSD\0\0"),
    )
    sdta = list_chunk(b"sdta", chunk(b"smpl", smpl))

    # One preset -> one instrument -> one mono sample, no external samples or music.
    phdr = (
        zname("Ember Probe") + record("HHHIII", 0, 0, 0, 0, 0, 0)
        + zname("EOP") + record("HHHIII", 0, 0, 1, 0, 0, 0)
    )
    pbag = record("HHHH", 0, 0, 2, 0)
    pmod = bytes(10)
    pgen = record("HHHH", 41, 0, 0, 0)  # instrument=0, terminal
    inst = zname("Ember Probe Instrument") + record("H", 0) + zname("EOI") + record("H", 1)
    ibag = record("HHHH", 0, 0, 2, 0)
    imod = bytes(10)
    igen = record("HHHH", 54, 0, 53, 0)  # one-shot, sample=0
    shdr = (
        zname("Ember Probe Sine") + record("IIIIIBbHH", 0, frames, 0, frames, rate, 60, 0, 0, 1)
        + zname("EOS") + record("IIIIIBbHH", 0, 0, 0, 0, 0, 0, 0, 0, 0)
    )
    pdta = list_chunk(
        b"pdta",
        chunk(b"phdr", phdr), chunk(b"pbag", pbag), chunk(b"pmod", pmod),
        chunk(b"pgen", pgen), chunk(b"inst", inst), chunk(b"ibag", ibag),
        chunk(b"imod", imod), chunk(b"igen", igen), chunk(b"shdr", shdr),
    )
    body = b"sfbk" + info + sdta + pdta
    path.write_bytes(b"RIFF" + struct.pack("<I", len(body)) + body)


def validate(path: Path) -> None:
    data = path.read_bytes()
    if data[:4] != b"RIFF" or data[8:12] != b"sfbk":
        raise SystemExit("bad RIFF SoundFont header")
    if struct.unpack_from("<I", data, 4)[0] + 8 != len(data):
        raise SystemExit("bad RIFF size")
    if b"LIST" not in data or b"INFO" not in data or b"sdta" not in data or b"pdta" not in data:
        raise SystemExit("missing required SoundFont chunks")
    for tag in (b"phdr", b"pbag", b"pmod", b"pgen", b"inst", b"ibag", b"imod", b"igen", b"shdr", b"smpl"):
        if tag not in data:
            raise SystemExit(f"missing {tag.decode()} chunk")


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("ember-probe.sf2"))
    build(target)
    validate(target)
    print(f"created {target} ({target.stat().st_size} bytes)")
