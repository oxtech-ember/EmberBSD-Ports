#!/bin/sh
# Run inside an EmberBSD 11.2 AArch64 VM with KiCad and the analyzer installed.
set -eu

prefix=${PKG_PREFIX:-/usr/pkg}
demo=${KICAD_ECC83:-$prefix/share/kicad/demos/ecc83/ecc83-pp.kicad_sch}
cli=${KICAD_CLI:-$prefix/bin/kicad-cli}
analyzer=${SCHEMATIC_ANALYZER:-$prefix/bin/schematic-analyzer}
python=${PYTHON:-python3.15}

for command in "$cli" "$analyzer" "$python"; do
	if [ ! -x "$command" ] && ! command -v "$command" >/dev/null 2>&1; then
		echo "missing executable: $command" >&2
		exit 1
	fi
done
test -r "$demo" || { echo "missing KiCad demo: $demo" >&2; exit 1; }

work=$(mktemp -d "${TMPDIR:-/tmp}/ecc83-accept.XXXXXXXX")
trap 'rm -rf "$work"' EXIT HUP INT TERM
before=$(sha256 -q "$demo")

# Give ERC the stock symbol/footprint tables without changing the VM user's profile.
export KICAD_CONFIG_HOME="$work/kicad-config"
mkdir -p "$KICAD_CONFIG_HOME/10.0" "$work/cache"
export XDG_CACHE_HOME="$work/cache"
tables="$prefix/share/kicad/template"
cp "$tables/fp-lib-table" "$tables/sym-lib-table" "$KICAD_CONFIG_HOME/10.0/"

"$analyzer" "$demo" --kicad-cli "$cli" --output "$work/report"
"$python" - "$work/report" <<'PY'
import json
from pathlib import Path
import sys

report_dir = Path(sys.argv[1])
model = json.loads((report_dir / "model.json").read_text(encoding="utf-8"))
report = json.loads((report_dir / "report.json").read_text(encoding="utf-8"))
counts = (len(model["components"]), len(model["nets"]),
          sum(len(net["nodes"]) for net in model["nets"]))
if counts != (15, 13, 33):
    raise SystemExit(f"expected 15 components, 13 nets, 33 pins; got {counts}")
violations = [v for sheet in model["erc"]["sheets"] for v in sheet["violations"]]
if violations:
    raise SystemExit(f"expected zero KiCad ERC violations, got {len(violations)}")
if report["electrical_checks"] != "not-requested":
    raise SystemExit("unexpected electrical-facts check mode")
for name in ("index.html", "sheet-001.svg"):
    if not (report_dir / name).is_file():
        raise SystemExit(f"missing analyzer output: {name}")
print("ECC83 AArch64 acceptance passed: 15 components, 13 nets, 33 pins, zero ERC violations")
PY

after=$(sha256 -q "$demo")
test "$before" = "$after" || { echo "analyzer modified the source schematic" >&2; exit 1; }
