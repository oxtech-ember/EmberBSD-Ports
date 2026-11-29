# Origin: EmberBSD (AI-assisted). SPDX-License-Identifier: BSD-2-Clause
# Use the consumer's library directory in the installed dependency flags.
BEGIN {
	if (substr(ENVIRON["WX_BUILD_LIBDIR"], 1, 1) != "/")
		exit 1
	build_flag = "-L" ENVIRON["WX_BUILD_LIBDIR"]
}

/^ldlibs_[[:alnum:]_]+="/ {
	while ((pos = index($0, build_flag)) != 0)
		$0 = substr($0, 1, pos - 1) "-L${libdir}" substr($0, pos + length(build_flag))
}

{ print }
