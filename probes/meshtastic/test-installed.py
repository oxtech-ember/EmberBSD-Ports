#!/usr/pkg/bin/python3.15
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check the installed Meshtastic CLI and local protocol code without I/O."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


cli = Path(sys.executable).absolute().with_name("meshtastic-3.15")
require(cli.is_file(), f"installed CLI not found: {cli}")

help_result = subprocess.run(
    [str(cli), "--help"], capture_output=True, text=True, check=False
)
require(help_result.returncode == 0, f"CLI --help failed: {help_result.stderr}")
require("usage:" in help_result.stdout.lower(), "CLI --help has no usage text")
print(f"CLI --help: OK ({cli})")

ble_result = subprocess.run(
    [str(cli), "--ble-scan"], capture_output=True, text=True, check=False
)
require(ble_result.returncode != 0, "--ble-scan unexpectedly succeeded")
require(
    "BLE support is not installed." in ble_result.stdout + ble_result.stderr,
    "--ble-scan did not report that BLE support is unavailable",
)
print("BLE-disabled response: OK")

import serial
import meshtastic.serial_interface
import meshtastic.tcp_interface
from meshtastic.mesh_interface import MeshInterface
from meshtastic.protobuf import mesh_pb2, portnums_pb2

text = "offline test: hello mesh"
text_data = mesh_pb2.Data(
    portnum=portnums_pb2.PortNum.TEXT_MESSAGE_APP,
    payload=text.encode("utf-8"),
)
text_packet = mesh_pb2.Data.FromString(text_data.SerializeToString())
require(text_packet.portnum == portnums_pb2.PortNum.TEXT_MESSAGE_APP, "text port mismatch")
require(text_packet.payload.decode("utf-8") == text, "text payload mismatch")
print("protobuf text packet round-trip: OK")

position = mesh_pb2.Position(
    latitude_i=377749000,
    longitude_i=-1224194000,
    altitude=15,
)
position_data = mesh_pb2.Data(
    portnum=portnums_pb2.PortNum.POSITION_APP,
    payload=position.SerializeToString(),
)
position_packet = mesh_pb2.Data.FromString(position_data.SerializeToString())
position_decoded = mesh_pb2.Position.FromString(position_packet.payload)
require(
    (position_decoded.latitude_i, position_decoded.longitude_i, position_decoded.altitude)
    == (377749000, -1224194000, 15),
    "position payload mismatch",
)
print("protobuf position packet round-trip: OK")

iface = MeshInterface.__new__(MeshInterface)
iface.nodesByNum = {
    42: {
        "num": 42,
        "user": {"longName": "Offline node", "id": "!0000002a", "shortName": "OFF"},
        "position": {"latitude": 37.7749, "longitude": -122.4194, "altitude": 15},
        "lastHeard": 0,
    }
}
iface.nodes = {"!0000002a": iface.nodesByNum[42]}
iface.localNode = SimpleNamespace(nodeNum=1)
table_output = StringIO()
with redirect_stdout(table_output):
    table = iface.showNodes(
        showFields=["user.longName", "user.id", "position.latitude", "position.longitude"]
    )
require("Offline node" in table and "!0000002a" in table, "node table is missing fixture")
require(table_output.getvalue() == table + "\n", "node table was not printed as expected")
print("installed client node table via tabulate: OK")

require(serial is not None, "serial module did not import")
print("serial and TCP interface imports: OK (no device or socket opened)")
print("Installed Meshtastic offline checks passed.")
