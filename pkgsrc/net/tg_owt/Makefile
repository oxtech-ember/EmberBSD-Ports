# $NetBSD$
# Packaged providers and native BSD camera integration.
DISTNAME= tg_owt-b0f60203a4348eb4062346a18276170a499f9234
PKGNAME= tg_owt-0.0.20261209
CATEGORIES= net
MASTER_SITES= -https://github.com/desktop-app/tg_owt/archive/b0f60203a4348eb4062346a18276170a499f9234.tar.gz
HOMEPAGE= https://github.com/desktop-app/tg_owt/
COMMENT= WebRTC library used by Telegram Desktop
LICENSE= modified-bsd AND tg-owt-third-party
USE_LANGUAGES= c c++
USE_TOOLS+= pkg-config
# Keep WebRTC and its SFrame and SRTP providers on the same crypto ABI.
USE_BUILTIN.openssl= no
.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} == "NetBSD"
BUILDLINK_ABI_DEPENDS.libsrtp+= libsrtp>=2.8.3nb1
.endif
CMAKE_CONFIGURE_ARGS+= -DBUILD_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+= -DTG_OWT_PACKAGED_BUILD=ON
CMAKE_CONFIGURE_ARGS+= -DTG_OWT_USE_X11=ON
CMAKE_CONFIGURE_ARGS+= -DTG_OWT_USE_PIPEWIRE=ON
INSTALLATION_DIRS+= share/licenses/tg_owt
post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${WRKSRC}/src/AUTHORS ${WRKSRC}/src/PATENTS ${DESTDIR}${PREFIX}/share/licenses/tg_owt/
	${INSTALL_DATA} ${WRKSRC}/src/third_party/rnnoise/COPYING ${WRKSRC}/src/third_party/rnnoise/README.chromium ${DESTDIR}${PREFIX}/share/licenses/tg_owt/
.for component in common_audio/third_party/ooura common_audio/third_party/spl_sqrt_floor modules/third_party/fft modules/third_party/g711 modules/third_party/g722
	${INSTALL_DATA_DIR} ${DESTDIR}${PREFIX}/share/licenses/tg_owt/${component}
	${INSTALL_DATA} ${WRKSRC}/src/${component}/LICENSE ${WRKSRC}/src/${component}/README.chromium ${DESTDIR}${PREFIX}/share/licenses/tg_owt/${component}/
.endfor

.include "../../audio/libopus/buildlink3.mk"
.include "../../audio/pffft/buildlink3.mk"
.include "../../devel/abseil/buildlink3.mk"
.include "../../multimedia/ffmpeg9/buildlink3.mk"
.include "../../multimedia/libvpx/buildlink3.mk"
.include "../../multimedia/openh264/buildlink3.mk"
.include "../../multimedia/pipewire/buildlink3.mk"
.include "../../multimedia/dav1d/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../security/sframe/buildlink3.mk"
.include "../../security/libsrtp/buildlink3.mk"
.include "../../multimedia/libyuv/buildlink3.mk"
.include "../../devel/glib2/buildlink3.mk"
.include "../../mk/jpeg.buildlink3.mk"
.include "../../graphics/MesaLib/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../x11/libXcomposite/buildlink3.mk"
.include "../../x11/libXdamage/buildlink3.mk"
.include "../../x11/libXext/buildlink3.mk"
.include "../../x11/libXfixes/buildlink3.mk"
.include "../../x11/libXrandr/buildlink3.mk"
.include "../../x11/libXrender/buildlink3.mk"
.include "../../x11/libXtst/buildlink3.mk"
.include "../../devel/cmake/build.mk"

.include "../../mk/bsd.pkg.mk"
