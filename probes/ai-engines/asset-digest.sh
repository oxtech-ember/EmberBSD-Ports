# SPDX-License-Identifier: MIT
asset_sha256()
{
    if command -v sha256 >/dev/null 2>&1; then
        sha256 -q "$1"
    else
        shasum -a 256 "$1" | awk '{print $1}'
    fi
}
