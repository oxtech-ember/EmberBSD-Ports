# Origin: EmberBSD (AI-assisted).
.include "../../mk/bsd.prefs.mk"

# Recipes qualified together in the EmberBSD desktop profile.
_EMBERBSD_KAPPS_2612_RECIPES= archivers/ark devel/kcachegrind devel/kio-extras editors/kate \
    graphics/kdegraphics-mobipocket graphics/libkexiv2 multimedia/dragon \
    net/kdeconnect-kde sysutils/baloo-widgets sysutils/dolphin x11/konsole \
    games/blinken graphics/kcolorchooser math/kcalc time/ktimer \
    graphics/kruler misc/kteatime sysutils/filelight sysutils/ksystemlog \
    devel/kapptemplate misc/keditbookmarks misc/marble \
    misc/klettres misc/ktouch multimedia/kmix sysutils/kdf \
    games/kanagram games/khangman games/kfourinline games/knetwalk games/kollision \
    games/kpat games/ksnakeduel
.if !empty(_EMBERBSD_KAPPS_2612_RECIPES:M${PKGPATH})
KAPPSVER?= 26.12.0
.else
KAPPSVER?= 26.08.3
.endif
