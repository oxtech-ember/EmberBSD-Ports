# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Write minimal little-endian ELF64 files for provider interface tests."""
import struct


def shared_object(soname, symbols, *, executable=False, text=b''):
    """An ELF64 file with SONAME and dynamic symbols (name, type, size).

    text adds bytes that only the content hash sees, as a rebuild would.
    """
    dynstr = b'\0'
    def string(value):
        nonlocal dynstr
        offset = len(dynstr)
        dynstr += value.encode() + b'\0'
        return offset
    soname_offset = string(soname) if soname else None
    dynsym = b'\0' * 24
    for name, symbol_type, size in symbols:
        dynsym += struct.pack('<IBBHQQ', string(name), (1 << 4) | symbol_type, 0, 1, 0x1000, size)
    dynamic = (struct.pack('<qQ', 14, soname_offset) if soname else b'') + struct.pack('<qQ', 0, 0)
    shstrtab = b'\0.dynstr\0.dynsym\0.dynamic\0.shstrtab\0.text\0'
    body = [dynstr, dynsym, dynamic, shstrtab, text]
    offsets, position = [], 64
    for part in body:
        offsets.append(position)
        position += len(part)
    shoff = position
    sections = [b'\0' * 64,
                struct.pack('<IIQQQQIIQQ', 1, 3, 0, 0, offsets[0], len(dynstr), 0, 0, 1, 0),
                struct.pack('<IIQQQQIIQQ', 9, 11, 0, 0, offsets[1], len(dynsym), 1, 1, 8, 24),
                struct.pack('<IIQQQQIIQQ', 17, 6, 0, 0, offsets[2], len(dynamic), 1, 0, 8, 16),
                struct.pack('<IIQQQQIIQQ', 26, 3, 0, 0, offsets[3], len(shstrtab), 0, 0, 1, 0),
                struct.pack('<IIQQQQIIQQ', 36, 1, 6, 0, offsets[4], len(text), 0, 0, 1, 0)]
    header = (b'\x7fELF\x02\x01\x01' + b'\0' * 9 +
              struct.pack('<HHIQQQIHHHHHH', 2 if executable else 3, 183, 1, 0, 0, shoff, 0, 64, 56, 0,
                          64, len(sections), 4))
    return header + b''.join(body) + b''.join(sections)
