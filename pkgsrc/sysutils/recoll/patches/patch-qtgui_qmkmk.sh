$NetBSD$

Use the pkgsrc job budget and the target binary produced by qmake.

--- qtgui/qmkmk.sh.orig
+++ qtgui/qmkmk.sh
@@ -12,25 +12,10 @@
 QMAKE=${QMAKE:-qmake}
 MAKE=${MAKE:-make}
 
-ncpus=2
-if which nproc > /dev/null ; then
-    ncpus=`nproc`
-elif which sysctl > /dev/null ; then
-    ncpus=`sysctl hw.ncpu | awk '{print $2}'`
-elif test -f /proc/cpuinfo ; then
-    ncpus=`grep -E '^processor[        ]*:' /proc/cpuinfo | wc -l`
-fi
-if test -z "$ncpus" ; then
-    ncpus=1
-fi
 
-cd $dir
-${QMAKE} $fn $*
-${MAKE} -j $ncpus
-
-if test `uname -s` = Darwin ; then
-    # qmake will create a recoll.app and put the bin in there. The alternative to an installation
-    # to $bindir would be to create the full bundle in place but this would make things extremely
-    # different on the mac
-    cp -p recoll.app/Contents/MacOS/recoll recoll
-fi
+cd "$dir"
+${QMAKE} "$fn" "$@"
+case " ${MAKEFLAGS:-} " in
+    *" --jobserver-auth=fifo:"*) exec "${MAKE}" ;;
+    *) exec "${MAKE}" -j "${RECOLL_JOBS:-1}" ;;
+esac
