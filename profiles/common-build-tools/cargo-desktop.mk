# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Use the registry versions in the verified pkgsrc inputs. Keep each Git
# revision from the application lockfile. Resolve once before the frozen build.
.if defined(DESKTOP_WGPU_MANIFESTS)
EMBER_CARGO_PATCH_SET=	yes
EMBER_CARGO_PATCH_CRATES+=	x11rb-0.14.0 arboard-3.7.0
EMBER_CARGO_PATCH_CRATES+=	image-0.25.10 wayland-scanner-0.31.11
.endif
# Apply adapters only when this application selects both sides of the API.
.if !empty(CARGO_CRATE_DEPENDS:Mtarget-lexicon-0.13.6)
EMBER_CARGO_PATCH_CRATES+=	cfg-expr-0.20.11
.endif
.if !empty(CARGO_CRATE_DEPENDS:Mxcb-1.7.1) && !empty(CARGO_CRATE_DEPENDS:Mquick-xml-0.42.0)
EMBER_CARGO_PATCH_CRATES+=	xcb-1.7.1
.endif
.if !empty(CARGO_CRATE_DEPENDS:Matspi-0.30.0) && !empty(CARGO_CRATE_DEPENDS:Mzbus-6.7.0)
EMBER_CARGO_PATCH_CRATES+=	accesskit_unix-0.24.2 accesskit_atspi_common-0.21.2
EMBER_CARGO_PATCH_CRATES+=	atspi-0.30.0 atspi-common-0.14.0 atspi-proxies-0.14.0
.endif
.if !empty(CARGO_CRATE_DEPENDS:Mzbus-secret-service-keyring-store-1.0.1) && !empty(CARGO_CRATE_DEPENDS:Msecret-service-6.0.0)
EMBER_CARGO_PATCH_CRATES+=	zbus-secret-service-keyring-store-1.0.1
.endif
# Select the shared patches for the resolved desktop inputs.
.for _crate in aligned-vec-0.6.4 allsorts-azul-0.17.4 arg_enum_proc_macro-0.3.4 \
		ash-0.38.0+1.3.281 asn1-rs-0.7.2 asn1-rs-derive-0.7.0 \
		asn1-rs-impl-0.3.0 async-imap-0.12.0 atk-sys-0.18.2 \
		av-scenechange-0.25.0 bindgen-0.72.1 boa_engine-0.22.0 \
		cairo-rs-0.18.5 cairo-sys-rs-0.18.2 cairo-sys-rs-0.22.9 \
		calcard-0.3.14 calloop-0.13.0 candle-core-0.11.1 \
		chrono-tz-0.10.4 clang-sys-1.9.1 cosmic-text-0.19.0 \
		cpal-0.18.2 criterion-0.8.2 criterion-plot-0.8.2 \
		cssparser-0.38.0 dashmap-6.2.1 dav1d-sys-0.8.3 \
		der-parser-10.0.0 derive_builder_core-0.20.2 derive_builder_macro-0.20.2 \
		dhat-0.3.3 dlib-0.5.3 drm-0.14.1 \
		dynify-macros-0.1.2 earcutr-0.5.0 enumflags2_derive-0.7.12 \
		enumn-0.1.14 ews_proc_macros-0.1.0 exr-1.74.3 \
		faer-core-0.17.1 fallible_collections-0.4.9 fancy-regex-0.17.0 \
		fancy-regex-0.19.2 fancy-regex-0.20.2 fancy-regex-0.21.0 \
		flo_curves-0.8.1 float8-0.7.0 fluent-bundle-0.16.0 \
		fluent-langneg-0.14.2 fs-set-times-0.20.4 gdk-pixbuf-sys-0.18.0 \
		gdk-pixbuf-sys-0.22.9 gdk-sys-0.18.2 gdk4-sys-0.11.5 \
		gdk4-win32-sys-0.11.5 gemm-0.17.1 gemm-c32-0.17.1 \
		gemm-c64-0.17.1 gemm-common-0.17.1 gemm-f32-0.17.1 \
		gemm-f64-0.17.1 gettext-sys-0.27.1 gif-0.14.2 \
		gio-0.18.4 gio-sys-0.18.1 gio-sys-0.22.11 \
		gio-unix-sys-0.22.11 gio-win32-sys-0.22.9 gl_generator-0.14.0 \
		glam-0.34.3 glamx-0.3.1 glib-0.18.5 \
		glib-sys-0.18.1 glib-sys-0.22.11 glutin-0.32.3 \
		gobject-sys-0.18.0 gobject-sys-0.22.9 gpu-allocator-0.28.0 \
		graphene-sys-0.22.9 gsk4-sys-0.11.5 gtk-sys-0.18.2 \
		gtk4-sys-0.11.5 half-2.7.1 hashbrown-0.17.2 \
		hayro-0.10.0 hayro-ccitt-0.6.0 hayro-cmap-0.1.2 \
		hayro-font-0.6.0 hayro-interpret-0.10.0 hayro-jbig2-0.5.0 \
		hayro-postscript-0.2.0 hayro-syntax-0.10.0 hayro-write-0.11.0 \
		heapless-0.9.4 hickory-resolver-0.26.4 i18n-config-0.4.8 \
		i18n-embed-0.16.0 i18n-embed-impl-0.8.4 iced_fonts_macros-0.3.0 \
		ifc-lite-core-35.0.0 image-0.25.10 javascriptcore6-sys-0.6.0 \
		jni-0.21.1 jsonschema-0.49.9 jsonschema-0.66.1 \
		jxl-jbr-0.2.1 jxl-oxide-0.12.6 khronos-egl-6.0.0 \
		krilla-svg-0.8.1 lettre-0.11.26 libadwaita-sys-0.9.2 \
		libavif-0.15.0 libavif-sys-0.18.0+libavif.1.4.2 libspa-0.10.1 \
		libspa-sys-0.10.1 lopdf-0.38.0 lopdf-0.48.0 \
		lyon_tessellation-1.0.23 minicov-0.3.8 moka-0.12.16 \
		munge_macro-0.4.7 naga-31.0.1 naga-types-31.0.1 \
		nalgebra-0.35.0 nalgebra-macros-0.3.0 nano-gemm-0.2.2 \
		ndk-0.9.0 notify-9.0.0 num-0.4.3 \
		num-rational-0.4.2 num_enum_derive-0.7.6 oem_cp-2.1.2 \
		ouroboros_macro-0.18.5 pango-sys-0.18.0 pango-sys-0.22.11 \
		pangocairo-sys-0.22.9 parry2d-f64-0.31.1 parry3d-f64-0.31.1 \
		petgraph-0.8.3 phf_macros-0.14.0 pipewire-sys-0.10.1 \
		png-0.17.16 png-0.18.1 postcard-1.2.0 \
		profiling-procmacros-1.0.18 rand_core-0.9.5 ratex-font-0.1.16 \
		ratex-lexer-0.1.16 ratex-parser-0.1.16 rav1e-0.8.1 \
		rayon-cond-0.4.0 referencing-0.49.9 referencing-0.66.1 \
		reqwest-0.13.5 rstar-0.13.1 rten-0.28.0 \
		rten-model-file-0.28.0 rust-embed-8.14.0 rust-embed-impl-8.14.0 \
		rust-embed-utils-8.14.0 safetensors-0.7.0 safetensors-0.8.0 \
		sctk-adwaita-0.10.1 serde-reflection-0.7.0 serial_test-4.0.1 \
		simba-0.10.2 smithay-client-toolkit-0.19.2 smithay-client-toolkit-0.21.1 \
		smithay-clipboard-0.7.3 soup3-sys-0.9.0 spade-2.15.1 \
		stop-token-0.7.0 strict-num-0.2.0 string-interner-0.19.0 \
		string_cache-0.11.0 strum_macros-0.28.0 subsetter-0.2.6 \
		symphonia-format-riff-0.6.1 sysctl-0.5.5 sysctl-0.6.0 \
		tiff-0.11.3 tiny-skia-path-0.11.4 tiny-skia-path-0.12.0 \
		tiny-xlib-0.2.5 tokenizers-0.23.2 usvg-0.45.1 \
		usvg-0.47.0 usvg-0.51.0 vello_cpu-0.5.0 \
		wasmi-2.0.6 wasmtimer-0.4.6 wayland-backend-0.3.17 \
		wayland-server-0.31.14 webkit6-sys-0.6.0 wgpu-core-31.0.1 \
		wgpu-hal-31.0.1 wgpu-sync-31.0.1 x509-parser-0.18.1 \
		xml_struct_derive-1.0.0 yasna-0.6.0 zerocopy-derive-0.8.66 \
		zeroize_derive-1.5.0
.if !empty(CARGO_CRATE_DEPENDS:M${_crate})
EMBER_CARGO_PATCH_CRATES+=	${_crate}
.endif
.endfor
.include "../../lang/rust/emberbsd-cargo.mk"

_LOCKED_CONFIG=		${WRKDIR}/desktop-git.toml
_LOCKED_REGISTRY=	${WRKDIR}/desktop-registry
CARGO_ARGS=	--config ${_LOCKED_CONFIG} build --release --frozen ${DEFAULT_CARGO_ARGS} ${DESKTOP_CARGO_ARGS}

# Apply one patch to each selected Git workspace before Cargo links its members.
.if !empty(DESKTOP_GIT_PATCHES:Macadrust-*)
SUBST_CLASSES+=		acadrust-errors
SUBST_STAGE.acadrust-errors=	post-patch
SUBST_FILES.acadrust-errors=	../acadrust-*/Cargo.toml
SUBST_SED.acadrust-errors=	-e '/^whichever = /s/"0\.7"/"0.11.0"/'
.endif

# Apply upstream Git patches first. Apply dependency changes to the result
# after the post-patch prerequisites have completed all SUBST classes.
.if !empty(DESKTOP_GIT_PATCHES:U) || !empty(DESKTOP_SOURCE_PATCHES:U)
_DESKTOP_PATCHDIR=	${_PKGSRCDIR}/lang/rust/emberbsd-desktop-patches
post-patch: desktop-patch-git
.PHONY: desktop-patch-git
.for _phase _patchset in desktop-patch-git DESKTOP_GIT_PATCHES post-patch DESKTOP_SOURCE_PATCHES
.for _source _change in ${${_patchset}:U}
EMBERBSD_RECIPE_INPUTS+=	${_DESKTOP_PATCHDIR}/${_change}.patch
.endfor
${_phase}:
.for _source _change in ${${_patchset}:U}
	${RUN} for src in ${WRKDIR:Q}/${_source}; do \
		${PATCH} -s -d "$$src" -p0 -F0 < \
		    ${_DESKTOP_PATCHDIR:Q}/${_change}.patch; \
	done
.endfor
.endfor
.endif

pre-configure:
	${TOOL_PYTHONBIN} -B -I -S ${_PKGSRCDIR:Q}/lang/rust/emberbsd-cargo-git.py \
	    --lockfile ${WRKSRC}/Cargo.lock --work ${WRKDIR} --config ${_LOCKED_CONFIG} \
	    --registry-packages ${_LOCKED_REGISTRY}
	${RUN} cd ${CARGO_WRKSRC} && ${SETENV} ${MAKE_ENV} ${CARGO} --config ${_LOCKED_CONFIG} \
	    update --offline $$(${CAT} ${_LOCKED_REGISTRY})

.if defined(DESKTOP_WGPU_MANIFESTS)
SUBST_CLASSES+=		desktop-x11
SUBST_STAGE.desktop-x11=	post-patch
SUBST_FILES.desktop-x11=	../winit-*/Cargo.toml ${DESKTOP_X11_MANIFESTS}
SUBST_SED.desktop-x11=	-e '/^x11rb = /s/version = "[=]*0\.13[.0-9]*"/version = "0.14"/'

# Use one event loop, window toolkit and string type in the Git workspaces.
SUBST_CLASSES+=		desktop-winit
SUBST_STAGE.desktop-winit=	post-patch
SUBST_FILES.desktop-winit=	../winit-*/Cargo.toml ${DESKTOP_WINIT_MANIFESTS}
SUBST_SED.desktop-winit=	-e '/^smol_str = /s/"0\.2\(\.0\)*"/"0.3.7"/' \
				-e '/^calloop = /s/"0\.13\.0"/"0.14.5"/' \
				-e '/^rustix = /s/"0\.38\.4"/"1.1.6"/' \
				-e '/^sctk = /s/"0\.19\.2"/"0.21.1"/'

# wgpu 31 includes NetBSD GLES. The parking_lot feature was removed.
SUBST_CLASSES+=		desktop-gpu
SUBST_STAGE.desktop-gpu=	post-patch
SUBST_FILES.desktop-gpu=	${DESKTOP_WGPU_MANIFESTS}
SUBST_SED.desktop-gpu=	-e '/^wgpu = { version = "/s/version = "30[.0-9]*"/version = "31"/' \
			-e '/^wgpu = { version = "/s/version = "29"/version = "31"/' \
			-e '/^naga = { version = "/s/version = "29"/version = "31"/' \
			-e '/^wgpu = /s/"parking_lot", //'

.if ${OPSYS} == "NetBSD"
# The window toolkit opens these libraries at run time.
DEPENDS+=	MesaLib-[0-9]*:../../graphics/MesaLib
DEPENDS+=	libX11-[0-9]*:../../x11/libX11
DEPENDS+=	libxcb-[0-9]*:../../x11/libxcb
DEPENDS+=	libXcursor-[0-9]*:../../x11/libXcursor
DEPENDS+=	libXi-[0-9]*:../../x11/libXi
DEPENDS+=	libxkbcommon-[0-9]*:../../x11/libxkbcommon
.include "../../devel/wayland/buildlink3.mk"
.endif
.endif
