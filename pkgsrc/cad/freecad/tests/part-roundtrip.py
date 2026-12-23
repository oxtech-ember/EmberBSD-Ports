# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Run with the installed FreeCADCmd as a regular user. Require the PASS marker.
import os
from pathlib import Path
import tempfile

import FreeCAD as App
import Part


def check(condition, reason):
    if not condition:
        raise RuntimeError(reason)


lib = Path(App.getLibraryDir())
check(lib.is_absolute() and (lib / "Part.so").is_file(), "Invalid module directory")
check(os.path.samefile(Part.__file__, lib / "Part.so"), "Unexpected Part module")
with tempfile.TemporaryDirectory(prefix="freecad-part-") as work:
    path = Path(work) / "box.FCStd"
    doc = App.newDocument("BoxTest")
    box = doc.addObject("Part::Box", "SmokeBox")
    box.Length = 10
    box.Width = 20
    box.Height = 30
    box.Label = "Pièce 形状"
    doc.recompute()
    doc.saveAs(str(path))
    App.closeDocument(doc.Name)
    check(path.stat().st_size > 0, "Empty document")
    doc = App.openDocument(str(path))
    box = doc.getObject("SmokeBox")
    check(box is not None and box.Label == "Pièce 形状", "Invalid label")
    check(box.Shape.isValid(), "Invalid shape")
    check(abs(box.Shape.Volume - 6000.0) < 1e-7, "Invalid volume")
    App.closeDocument(doc.Name)

print("FREECAD-PART-PASS", flush=True)
