# SPDX-License-Identifier: BSD-2-Clause
# Keep target paths in the generated ImageMagick configuration.
BEGIN {
    sysroot = ENVIRON["IMAGEMAGICK_CROSS_SYSROOT"]
    sub(/\/+$/, "", sysroot)
}
{
    rest = $0
    while (sysroot != "" && (pos = index(rest, sysroot "/")) != 0) {
        printf "%s", substr(rest, 1, pos - 1)
        rest = substr(rest, pos + length(sysroot))
    }
    print rest
}
