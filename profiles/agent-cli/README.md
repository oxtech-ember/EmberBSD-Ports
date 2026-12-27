# Agent CLI toolchain profile

Console toolchain for AI agents driving EmberBSD devices: search,
data, repositories and transport.
Everything cross-builds on the development host and installs as
packages or static binaries on the board.

## Contents

| Tool | Recipe or source owner |
|---|---|---|
| jq | pkgsrc `devel/jq` |
| SQLite CLI | `databases/sqlite3` (common-build-tools) |
| rsync | pkgsrc `net/rsync` |
| libarchive (bsdtar) | pkgsrc `archivers/libarchive` |
| git | pkgsrc `devel/git-base` |
| yq | Go cross-build; see recipe policy |
| shfmt | Go cross-build |
| miller (mlr) | Go cross-build |
| gh | Go cross-build |
| graphviz | pkgsrc `graphics/graphviz` |

The Go tools build with the host Go toolchain
(`CGO_ENABLED=0 GOOS=netbsd GOARCH=arm64 go install ...@version`) —
static, dependency-free ARM64 binaries. Versions are pinned upstream
tags; pkgsrc yq is deliberately bypassed as its recipe is behind.

## Build

The private MAKECONF includes the common build-tools cross profile
plus `profiles/agent-cli/mk.conf`; `bmake package` in each recipe
directory produces installable `.tgz` in `PACKAGES/All`. Go tools are
built by `scripts/build-go-tools.sh` into a single staging prefix.

## Validation

See the wiki receipt for the board-level acceptance scenario (JSON/YAML
parsing, CSV reshaping, git operations over SSH, rsync artifact
delivery — all without a PTY).
