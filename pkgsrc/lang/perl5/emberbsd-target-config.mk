# EmberBSD target Perl Config paths for consumers that require target metadata.
.if !defined(_EMBERBSD_PERL_TARGET_CONFIG_MK)
_EMBERBSD_PERL_TARGET_CONFIG_MK= # defined
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && !defined(EMBERBSD_PERL_TARGET_CONFIG)
.include "${PKGSRCDIR}/lang/perl5/emberbsd-version.mk"
.  if ${MACHINE_PLATFORM} == "NetBSD-11.0-aarch64"
_EMBERBSD_PERL_TARGET_ARCHNAME=	aarch64-netbsd-thread-multi
.  elif ${MACHINE_PLATFORM} == "NetBSD-11.0-x86_64" || \
    ${MACHINE_PLATFORM} == "NetBSD-11.99.11-x86_64"
_EMBERBSD_PERL_TARGET_ARCHNAME=	x86_64-netbsd-thread-multi
.  else
.error Set EMBERBSD_PERL_TARGET_CONFIG for ${MACHINE_PLATFORM}; no target Config path is defined
.  endif
EMBERBSD_PERL_TARGET_CONFIG:=	${CROSS_DESTDIR}${LOCALBASE}/lib/perl5/${PERL5_VERSION}/${_EMBERBSD_PERL_TARGET_ARCHNAME}/Config.pm
.endif
.endif
