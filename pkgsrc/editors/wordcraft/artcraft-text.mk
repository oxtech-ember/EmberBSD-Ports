# $NetBSD$
# Origin: EmberBSD contributors (AI-assisted).
# HarfRust, Skrifa and Fontique exchange read-fonts types.
# Update all three together. Parley also needs the ICU4X 2.4 locale data.

_TEXT_MODULES=	font-catalog font-store i18n
.if ${ARTCRAFT_NAME} != "designcraft"
_TEXT_MODULES+=	font-manager font-subset ui-contract
.endif
.if ${ARTCRAFT_NAME} == "designcraft" || ${ARTCRAFT_NAME} == "lightcraft" || ${ARTCRAFT_NAME} == "effectcraft"
_TEXT_MODULES+=	fonts-build ui
.endif

SUBST_CLASSES+=			craft-fonts
SUBST_STAGE.craft-fonts=	post-patch
SUBST_FILES.craft-fonts=	../egui-*/Cargo.toml ../craft-libs-*/Cargo.toml \
				${_TEXT_MODULES:@m@../craft-libs-*/crates/${m}/Cargo.toml@} \
				${ARTCRAFT_TEXT_MANIFESTS:UCargo.toml}
.if ${ARTCRAFT_NAME} != "photocraft" && ${ARTCRAFT_NAME} != "vectorcraft"
SUBST_FILES.craft-fonts+= ../vectorcraft-*/Cargo.toml ../vectorcraft-*/crates/text/Cargo.toml
.endif
SUBST_SED.craft-fonts=	-e '/^harfrust = /s/0\.1[23][.0-9]*"/0.16.2"/' \
			-e '/^skrifa = /s/0\.4[4789][.0-9]*"/0.50.0"/' \
			-e '/^write-fonts = /s/0\.[45][48][.0-9]*"/0.56.0"/' \
			-e '/^fontique = /s/0\.11[.0-9]*"/0.14.0"/' \
			-e '/^parley = /s/0\.11[.0-9]*"/0.14.0"/' \
			-e '/^icu_[a-z_]* = /s/"~2\.3[.0-9]*"/"~2.4"/'

.if !empty(CARGO_CRATE_DEPENDS:Mboa_engine-0.22.0)
EMBER_CARGO_PATCH_CRATES+=	boa_engine-0.22.0 boa_parser-0.22.0
.endif

pre-configure: craft-locale-data
.PHONY: craft-locale-data
craft-locale-data:
	${RUN} for dir in ${WRKDIR}/craft-libs-*/crates/i18n/data; do \
		for file in "$$dir"/*.postcard "$$dir"/locales.rs; do \
			${CP} "${TOOLBASE}/share/craft-icu-data/$${file##*/}" "$$file"; \
		done; \
	done
