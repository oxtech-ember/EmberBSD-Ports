#!@RCD_SCRIPTS_SHELL@
#
# PROVIDE: gonic
# REQUIRE: DAEMON
#
. /etc/rc.subr

name="gonic"
rcvar=${name}
load_rc_config ${name}

: ${gonic_user:=@GONIC_USER@}
: ${gonic_group:=@GONIC_GROUP@}
command="@PREFIX@/bin/gonic"
command_args="-config-path @PKG_SYSCONFDIR@/config"
required_files="@PKG_SYSCONFDIR@/config"

run_rc_command "$1"
