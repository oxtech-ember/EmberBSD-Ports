# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
# Include after setting EMBERBSD_HOST_PREFIX and before the cross profile.
# Preserve target flags and DBus options across the host configuration, while
# native dependencies retain the host values from that same configuration.
USE_CROSS_COMPILE?=yes

.if !defined(EMBERBSD_HOST_PREFIX) || empty(EMBERBSD_HOST_PREFIX)
.error Set EMBERBSD_HOST_PREFIX before including host-config.mk
.endif
EMBERBSD_HOST_MAKECONF?=${EMBERBSD_HOST_PREFIX}/etc/mk.conf
.if !exists(${EMBERBSD_HOST_MAKECONF})
.error Host make configuration does not exist: ${EMBERBSD_HOST_MAKECONF}
.endif

.for _ember_host_flag in CPPFLAGS CFLAGS CXXFLAGS LDFLAGS PKG_OPTIONS.dbus
.if defined(${_ember_host_flag})
_EMBER_HOST_CONFIG_${_ember_host_flag}_DEFINED=yes
_EMBER_HOST_CONFIG_${_ember_host_flag}:=${${_ember_host_flag}}
.else
_EMBER_HOST_CONFIG_${_ember_host_flag}_DEFINED=no
.endif
.endfor

.include "${EMBERBSD_HOST_MAKECONF}"

# Node keys its pkgsrc work directory by its selected host providers. Set the
# defaults before the package makefile snapshots phase-cache paths in bsd.prefs.mk.
.if ${USE_CROSS_COMPILE:tl} == "yes"
NODE_HOST_PROVIDER_PREFIX?=${EMBERBSD_HOST_PREFIX}
NODE_HOST_ICU_PREFIX?=${NODE_HOST_PROVIDER_PREFIX}
.for _ember_host_flag in CPPFLAGS CFLAGS CXXFLAGS LDFLAGS PKG_OPTIONS.dbus
.if ${_EMBER_HOST_CONFIG_${_ember_host_flag}_DEFINED} == "yes"
${_ember_host_flag}:=${_EMBER_HOST_CONFIG_${_ember_host_flag}}
.else
.undef ${_ember_host_flag}
.endif
.endfor
.endif

# Native SDK host tools require the session bus, not system integration.
.if ${USE_CROSS_COMPILE:tl} == "no"
PKG_OPTIONS.dbus?= -dbus-system
.endif
