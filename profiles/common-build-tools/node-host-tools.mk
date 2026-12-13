# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Use the native interpreter for generators. Fetch runs before tool installation.
.if !defined(EMBER_NODE_HOST_TOOLS_MK)
EMBER_NODE_HOST_TOOLS_MK:=

_NODEJS_TOOL_DEPENDENCY= nodejs>=26.13.1<27:../../lang/nodejs
.if ${NODEJS_FOR_FETCH:Uno} == "yes"
BOOTSTRAP_DEPENDS+= ${_NODEJS_TOOL_DEPENDENCY}
.else
TOOL_DEPENDS+= ${_NODEJS_TOOL_DEPENDENCY}
.endif

# Check at the first consuming phase. The graph can install Node.js after parsing.
.PHONY: nodejs-check-tool
nodejs-check-tool:
.if empty(TOOLBASE:M/*)
	${FAIL_MSG} "Node.js requires an absolute TOOLBASE"
.else
	${RUN}${TEST} -x ${TOOLBASE:Q}/bin/node || ${FAIL_MSG} "Install lang/nodejs in the native tool prefix"
.endif
.endif
