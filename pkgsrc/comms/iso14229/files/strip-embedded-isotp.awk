# The upstream single-file release embeds isotp-c. Replace that block with
# the shared isotp-c package header and omit its implementation from the UDS
# archive. Keep iso14229's transport adapter, which calls the shared API.
mode == "header" && /^#line 1 "src\/tp\/isotp-c\/isotp_config.h"$/ {
    print "#include <isotp/isotp.h>"
    skipping = 1
    next
}
mode == "header" && skipping && /^#line 1 "src\/tp\/isotp_c.h"$/ {
    print "#endif // if defined(UDS_TP_ISOTP_C)"
    skipping = 0
}
mode == "header" && skipping { next }
mode == "source" && /^#line 1 "src\/tp\/isotp-c\/isotp.c"$/ {
    print "#endif // if defined(UDS_TP_ISOTP_C)"
    skipping = 1
    next
}
mode == "source" && skipping { next }
{ print }
