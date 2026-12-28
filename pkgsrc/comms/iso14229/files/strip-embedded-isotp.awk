# The release amalgamation puts one complete ISO-TP block in each file.
# Match its outer guards. The #line directives are optional under UDS_LINES.
# Transport ABI definitions come from the installed isotp_config.h.
!skip && mode == "header" && /^#ifdef ISO_TP_USER_SEND_CAN_ARG$/ { flags = 1 }
flags { if ($0 == "#define ISO_TP_NO_FORMATTED_ERRORS 1") flags = 0; next }
/^#if defined\(UDS_TP_ISOTP_C\)$/ {
    if (++blocks != 1) exit 1
    skip = 1
    if (mode == "header") {
        print
        print "#include <isotp/isotp.h>"
        print "#endif"
    }
    next
}
skip && /^#endif \/\/ if defined\(UDS_TP_ISOTP_C\)$/ { skip = 0; next }
!skip { print }
END { if (blocks != 1 || flags || skip) exit 1 }
