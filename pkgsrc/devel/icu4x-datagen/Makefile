# $NetBSD$
# Origin: ICU4X contributors. EmberBSD packaging (AI-assisted).

DISTNAME=	icu4x-datagen-2.4.0
CATEGORIES=	devel
MASTER_SITES=	https://static.crates.io/crates/icu4x-datagen/
EXTRACT_SUFX=	.crate

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://icu4x.unicode.org/
COMMENT=	Offline ICU4X data generator for local Unicode archives
LICENSE=	unicode-v3

USE_LANGUAGES=	c c++
RUST_REQ=	1.88
RUSTFLAGS+=	--remap-path-prefix=${WRKDIR}=.
DESKTOP_CARGO_ARGS=	--no-default-features --features blob_exporter,provider,rayon \
			--bin icu4x-datagen
INSTALLATION_DIRS=	bin share/licenses/icu4x-datagen

do-install:
	${RUN} target=${EMBER_CARGO_TARGET:Q}; \
	    test -n "$$target" || target=$$(${EMBER_CARGO_PREFIX}/bin/rustc --print host-tuple); \
	    ${INSTALL_PROGRAM} ${EMBER_CARGO_OUTPUT}/$$target/release/icu4x-datagen ${DESTDIR}${PREFIX}/bin/
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/icu4x-datagen/

.include "cargo-depends.mk"
.include "../../lang/rust/emberbsd-cargo-desktop.mk"
.include "../../mk/bsd.pkg.mk"
