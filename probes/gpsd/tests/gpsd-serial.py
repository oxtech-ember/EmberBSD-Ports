# SPDX-License-Identifier: MIT
"""Exercise the serial header reader used by the installed gpsfake."""

from tempfile import NamedTemporaryFile

from gps.fake import TestLoad

with NamedTemporaryFile() as track:
    track.write(b"#Serial: 4800 8N1\n$GPGLL,4916.45,N,12311.12,W,225444,A,*1D\r\n")
    track.seek(0)
    data = TestLoad(track)
    if data.serial != (4800, 8, "N", 1) or not data.sentences:
        raise SystemExit("gpsfake did not recognize the NMEA serial settings")
