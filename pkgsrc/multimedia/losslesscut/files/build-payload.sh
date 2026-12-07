#!/bin/sh
# Build and stage the application payload with the selected host Node.js.
set -eu

if [ "$#" -ne 4 ]; then
    printf '%s\n' 'Usage: build-payload.sh /path/to/node /path/to/yarn-cache.tar.gz /path/to/app.asar /path/to/licenses.txt' >&2
    exit 1
fi

node=$1
cache_archive=$2
output=$3
licenses=$4
source_dir=$(pwd -P)
yarn="$source_dir/.yarn/releases/yarn-4.18.0.cjs"

export YARN_ENABLE_GLOBAL_CACHE=0
export YARN_GLOBAL_FOLDER="$source_dir/.yarn/global"
export YARN_ENABLE_MIRROR=0
export YARN_CACHE_FOLDER="$source_dir/.yarn/cache"
export YARN_ENABLE_IMMUTABLE_CACHE=1
export YARN_ENABLE_NETWORK=0
export YARN_ENABLE_SCRIPTS=0
export YARN_CHECKSUM_BEHAVIOR=throw
export ELECTRON_SKIP_BINARY_DOWNLOAD=1

tar -xf "$cache_archive"
"$node" "$yarn" install --immutable --immutable-cache --mode=skip-build
"$node" "$yarn" exec electron-vite build
"$node" "$yarn" licenses generate-disclaimer -R > "$licenses"

stage=$(mktemp -d "${TMPDIR:-/tmp}/losslesscut-payload.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
trap 'exit 1' HUP INT TERM

mkdir -p "$stage/project"
cp package.json yarn.lock .yarnrc.yml "$stage/project"
mkdir -p "$stage/project/.yarn"
cp -R .yarn/patches .yarn/plugins "$stage/project/.yarn"
(
    cd "$stage/project"
    "$node" - <<'JS'
const fs = require('node:fs');
const source = require('./package.json');
delete source.scripts;
fs.writeFileSync('package.json', JSON.stringify(source));
JS
    YARN_IGNORE_PATH=1 "$node" "$yarn" workspaces focus --production
)

mkdir -p "$stage/app"
mv "$stage/project/node_modules" "$stage/app/"
rm -f "$stage/app/node_modules/.yarn-state.yml"
cp -R out locales "$stage/app/"
cp LICENSE "$stage/app/"
"$node" - "$stage/app" "$output" <<'JS'
const fs = require('node:fs');
const path = require('node:path');
const asar = require('@electron/asar');

const [directory, output] = process.argv.slice(2);
const { name, productName, version, main, type, license, description, author, desktopName } = require('./package.json');
const metadata = { name, productName, version, main, type, license, description, author, desktopName };
fs.writeFileSync(path.join(directory, 'package.json'), JSON.stringify(metadata, null, 2) + '\n');
asar.createPackage(directory, output).catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
JS
