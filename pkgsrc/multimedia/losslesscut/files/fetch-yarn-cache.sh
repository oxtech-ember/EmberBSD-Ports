#!/bin/sh
# Run in a clean extraction of the pinned LosslessCut source.
set -eu

if [ "$#" -ne 3 ]; then
    printf '%s\n' 'Usage: fetch-yarn-cache.sh /path/to/node /path/to/python3 /path/to/new-cache.tar.gz' >&2
    exit 1
fi

node=$1
python=$2
output=$3

mkdir .yarn/cache
export YARN_ENABLE_GLOBAL_CACHE=0
export YARN_GLOBAL_FOLDER="$(pwd -P)/.yarn/global"
export YARN_ENABLE_MIRROR=0
export YARN_CACHE_FOLDER="$(pwd -P)/.yarn/cache"
export YARN_ENABLE_SCRIPTS=0
export YARN_CHECKSUM_BEHAVIOR=throw
export ELECTRON_SKIP_BINARY_DOWNLOAD=1
"$node" .yarn/releases/yarn-4.18.0.cjs install --immutable --mode=skip-build

"$python" - "$output" <<'PY'
import gzip
from pathlib import Path
import sys
import tarfile

archive = Path(sys.argv[1])
cache = Path(".yarn/cache")

with archive.open("xb") as output, gzip.GzipFile(
    filename="", mode="wb", fileobj=output, mtime=0
) as compressed, tarfile.open(
    fileobj=compressed, mode="w|", format=tarfile.GNU_FORMAT
) as tar:
    for source in sorted(cache.glob("*.zip")):
        info = tar.gettarinfo(str(source), arcname=str(source))
        info.mtime = 0
        info.uid = info.gid = 0
        info.uname = info.gname = "root"
        info.mode = 0o644
        with source.open("rb") as entry:
            tar.addfile(info, entry)
PY
