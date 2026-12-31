# $NetBSD$

# Let SIP's make subprocess join the bulk FIFO. Passing --jobs here would
# create a private serial make and would bypass the cross-bulk worker.
.if defined(EMBERBSD_BULK_WORKER_RUNNER) && defined(EMBERBSD_BULK_WORKER_BUDGET)
MAKE_ENV+=	PYQT6_GMAKE=${GMAKE:Q}
MAKE_ENV+=	PYQT6_WORKER_PYTHON=${EMBERBSD_HOST_PYTHON:Q}
MAKE_ENV+=	PYQT6_WORKER_RUNNER=${EMBERBSD_BULK_WORKER_RUNNER:Q}
MAKE_ENV+=	PYQT6_WORKER_BUDGET=${EMBERBSD_BULK_WORKER_BUDGET:Q}
MAKE_ENV+=	PYQT6_WORKER_JOBS=${_MAKE_JOBS_N:U1}
MAKE_ENV+=	PYQT6_WORKER_SAFE=${MAKE_JOBS_SAFE:Uyes:tl}
MAKE_ENV+=	PYQT6_WORKER_CAPPED=${MAKE_JOBS.${PKGPATH}:Dyes:Uno}
MAKE_ENV+=	PYQT6_SDK_SOURCE=${EMBERBSD_SDK_SOURCE:Q}
_PYQT6_MAKE:=	${.PARSEDIR:tA}/files/pyqt6-make
pre-build: pyqt6-make-wrapper
.PHONY: pyqt6-make-wrapper
pyqt6-make-wrapper:
	${LN} -sf ${_PYQT6_MAKE} ${TOOLS_DIR}/bin/make
.elif defined(MAKE_JOBS) && !empty(MAKE_JOBS) && !(defined(MAKE_JOBS_SAFE) && ${MAKE_JOBS_SAFE:U:tl} == no)
WHEEL_ARGS+=	-C=--jobs=${MAKE_JOBS}
.endif
