# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Publish native Python extension settings.
# Optional triplet: the build machine GNU platform of a native NetBSD build.
# A seed or compiler tool named <dir>/<triplet>-<tool> is published as <tool>.
function replace_literal(line, old, new,    at, result) {
    while ((at = index(line, old)) > 0) {
        result = result substr(line, 1, at - 1) new
        line = substr(line, at + length(old))
    }
    return result line
}
# Only compiler and binutils names: other text may contain the triplet.
function tool_name(token) {
    return token ~ "^(gcc|g[+][+]|cc|c[+][+]|cpp|clang|clang[+][+]|gfortran)(-[0-9][0-9.]*)?$" ||
        token ~ "^(ar|as|ld|ld[.](bfd|gold|lld)|nm|objcopy|objdump|ranlib|readelf|size|strings|strip|addr2line|gcc-ar|gcc-nm|gcc-ranlib)$"
}
function strip_triplet(line, triplet,    marker, result, at, head, rest, token) {
    marker = triplet "-"
    result = ""
    while ((at = index(line, marker)) > 0) {
        head = substr(line, 1, at - 1)
        rest = substr(line, at + length(marker))
        token = ""
        if (match(rest, "^[A-Za-z0-9+._-]+"))
            token = substr(rest, 1, RLENGTH)
        if (token != "" && tool_name(token)) {
            # Drop the directory that leads to the tool, if there is one.
            if (substr(head, length(head)) == "/" && match(head, "/[A-Za-z0-9+._/-]*$"))
                head = substr(head, 1, RSTART - 1)
            result = result head token
            line = substr(rest, length(token) + 1)
        } else {
            result = result head marker
            line = rest
        }
    }
    return result line
}
BEGIN {
    if (work !~ /^\/.+/ || source !~ /^\/.+/ || ports !~ /^\/.+/ || prefix !~ /^\/.+/)
        exit 2
    if (triplet != "" && triplet !~ /^[A-Za-z0-9_.]+-[A-Za-z0-9_.]*-[A-Za-z0-9_.]+$/)
        exit 2
}
{
    line = replace_literal($0, work "/.tools/bin/", "")
    line = replace_literal(line, work "/.cwrapper/bin/", "")
    line = replace_literal(line, work "/.buildlink", prefix)
    line = replace_literal(line, source, ".")
    line = replace_literal(line, work, ".")
    line = replace_literal(line, ports, "/usr/pkgsrc")
    if (owner != "" && group != "")
        line = replace_literal(line, " -o " owner " -g " group, "")
    if (triplet != "")
        line = strip_triplet(line, triplet)
    print line
}
