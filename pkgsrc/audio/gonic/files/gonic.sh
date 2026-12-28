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
pidfile="@VARBASE@/lib/gonic/gonic.pid"
procname="@PREFIX@/bin/gonic"
command="@PREFIX@/sbin/daemonize"
command_args="-p ${pidfile} ${procname} -config-path @PKG_SYSCONFDIR@/config"
required_files="@PKG_SYSCONFDIR@/config"

run_rc_command "$1"
