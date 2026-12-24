# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
"""Check the installed Telegram Desktop integration without starting the client."""

from argparse import ArgumentParser
from configparser import ConfigParser
from pathlib import Path
from shlex import split
from xml.etree import ElementTree
import os


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def section(path, name):
    data = ConfigParser(interpolation=None, delimiters=("=",))
    data.optionxform = str
    with path.open(encoding="utf-8") as stream:
        data.read_file(stream)
    return data[name]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Installed system root or SDK sysroot")
    args = parser.parse_args()
    prefix = args.root / "usr/pkg"
    share = prefix / "share"
    app_id = "org.telegram.desktop"
    desktop = app_id + ".desktop"
    launcher = section(share / "applications" / desktop, "Desktop Entry")
    command = split(launcher["Exec"])
    check(launcher["Type"] == "Application" and command[0] == "Telegram"
          and "%U" in command, "Invalid desktop command or URL argument")
    check("x-scheme-handler/tg" in launcher["MimeType"].split(";"),
          "Missing tg: handler")
    check(launcher.getboolean("DBusActivatable"), "D-Bus activation is off")
    service = section(share / "dbus-1/services" / (app_id + ".service"), "D-BUS Service")
    check(service["Name"] == app_id and split(service["Exec"]) == ["/usr/pkg/bin/Telegram"],
          "D-Bus activation does not select the installed client")
    client = prefix / "bin/Telegram"
    check(client.is_file() and os.access(client, os.X_OK), "No executable Telegram client")
    metadata = ElementTree.parse(share / "metainfo" / (app_id + ".metainfo.xml"))
    check(metadata.findtext("id") == app_id and
          metadata.findtext("launchable[@type='desktop-id']") == desktop,
          "AppStream does not select the desktop entry")
    check(metadata.findtext("name") == launcher["Name"] == "Unofficial Telegram Desktop",
          "Expected the registered third-party application name")
    check(launcher["Icon"] == app_id, "Unexpected launcher icon")
    # Use the package manifest also for the status icons and the license notices.
    manifest = Path(__file__).resolve().parents[1] / "PLIST"
    for line in manifest.read_text().splitlines():
        relative = line.removeprefix("${PLIST.unixdesktop}")
        if relative.startswith(("share/icons/", "share/licenses/")):
            path = prefix / relative
            check(path.is_file() and path.stat().st_size, f"Missing or empty {relative}")
            if path.suffix == ".svg":
                tag = ElementTree.parse(path).getroot().tag
                check(tag.rsplit("}", 1)[-1] == "svg", f"Invalid SVG in {relative}")


if __name__ == "__main__":
    main()
