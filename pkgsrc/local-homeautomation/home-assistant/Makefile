# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	homeassistant-2026.12.3
PKGNAME=	${DISTNAME:S/homeassistant/home-assistant/}
CATEGORIES=	local-homeautomation
MASTER_SITES=	${MASTER_SITE_PYPI:=h/homeassistant/}

HOMEPAGE=	https://www.home-assistant.io/
COMMENT=	Local home automation with a web interface, MQTT and event history
LICENSE=	apache-2.0

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=84.2.1:../../devel/py-setuptools
DEPENDS+=	${PYPKGPREFIX}-JWT>=2.15.1:../../textproc/py-JWT
DEPENDS+=	${PYPKGPREFIX}-OpenSSL>=26.5.1:../../security/py-OpenSSL
DEPENDS+=	${PYPKGPREFIX}-Pillow>=13.0.0:../../graphics/py-Pillow
DEPENDS+=	${PYPKGPREFIX}-aiodns>=4.0.4:../../net/py-aiodns
DEPENDS+=	${PYPKGPREFIX}-aiogithubapi>=26.0.0:../../devel/py-aiogithubapi
DEPENDS+=	${PYPKGPREFIX}-aiohasupervisor>=0.11.0:../../devel/py-aiohasupervisor
DEPENDS+=	${PYPKGPREFIX}-aiohttp-asyncmdnsresolver>=0.2.0:../../net/py-aiohttp-asyncmdnsresolver
DEPENDS+=	${PYPKGPREFIX}-aiohttp-cors>=0.8.1:../../www/py-aiohttp-cors
DEPENDS+=	${PYPKGPREFIX}-aiohttp-fast-zlib>=0.3.0:../../www/py-aiohttp-fast-zlib
DEPENDS+=	${PYPKGPREFIX}-aiohttp>=3.14.5:../../www/py-aiohttp
DEPENDS+=	${PYPKGPREFIX}-aiozoneinfo>=0.2.3:../../time/py-aiozoneinfo
DEPENDS+=	${PYPKGPREFIX}-annotatedyaml>=1.0.2:../../devel/py-annotatedyaml
DEPENDS+=	${PYPKGPREFIX}-astral>=3.2:../../time/py-astral
DEPENDS+=	${PYPKGPREFIX}-async-interrupt>=1.2.2:../../devel/py-async-interrupt
DEPENDS+=	${PYPKGPREFIX}-atomicwrites>=1.4.1:../../devel/py-atomicwrites
DEPENDS+=	${PYPKGPREFIX}-attrs>=26.1.0:../../devel/py-attrs
DEPENDS+=	${PYPKGPREFIX}-audioop-lts>=0.3.1:../../audio/py-audioop-lts
DEPENDS+=	${PYPKGPREFIX}-awesomeversion>=25.8.0:../../devel/py-awesomeversion
DEPENDS+=	${PYPKGPREFIX}-bcrypt>=5.1.0:../../security/py-bcrypt
DEPENDS+=	${PYPKGPREFIX}-certifi>=2021.5.30:../../security/py-certifi
DEPENDS+=	${PYPKGPREFIX}-ciso8601>=2.4.1:../../time/py-ciso8601
DEPENDS+=	${PYPKGPREFIX}-dateutil>=4.0.0:../../time/py-dateutil
DEPENDS+=	${PYPKGPREFIX}-cronsim>=2.9:../../devel/py-cronsim
DEPENDS+=	${PYPKGPREFIX}-cryptography>=51.0.1:../../security/py-cryptography
DEPENDS+=	${PYPKGPREFIX}-fnv-hash-fast>=2.0.3:../../devel/py-fnv-hash-fast
DEPENDS+=	${PYPKGPREFIX}-home-assistant-frontend>=20261223.0:../../www/py-home-assistant-frontend
DEPENDS+=	${PYPKGPREFIX}-httpx2>=2.18.2:../../www/py-httpx2
DEPENDS+=	${PYPKGPREFIX}-ifaddr>=0.2.0:../../net/py-ifaddr
DEPENDS+=	${PYPKGPREFIX}-jinja2>=3.1.6:../../textproc/py-jinja2
DEPENDS+=	${PYPKGPREFIX}-lru-dict>=1.4.1:../../devel/py-lru-dict
DEPENDS+=	${PYPKGPREFIX}-meteorjson-orjson>=0.1.0:../../textproc/py-meteorjson-orjson
DEPENDS+=	${PYPKGPREFIX}-meteorjson>=3.13.0nb1:../../textproc/py-meteorjson
DEPENDS+=	${PYPKGPREFIX}-packaging>=23.1:../../devel/py-packaging
DEPENDS+=	${PYPKGPREFIX}-paho-mqtt>=2.2.0:../../net/py-paho-mqtt
DEPENDS+=	${PYPKGPREFIX}-probatio>=0.13.0:../../devel/py-probatio
DEPENDS+=	${PYPKGPREFIX}-propcache>=0.5.4:../../devel/py-propcache
DEPENDS+=	${PYPKGPREFIX}-psutil-home-assistant>=0.0.1:../../sysutils/py-psutil-home-assistant
DEPENDS+=	${PYPKGPREFIX}-requests>=2.34.2:../../devel/py-requests
DEPENDS+=	${PYPKGPREFIX}-securetar>=2026.12.2:../../security/py-securetar
DEPENDS+=	${PYPKGPREFIX}-serial>=3.5:../../comms/py-serial
DEPENDS+=	${PYPKGPREFIX}-slugify>=10.0.1:../../devel/py-slugify
DEPENDS+=	${PYPKGPREFIX}-sqlalchemy>=2.1.10:../../databases/py-sqlalchemy
DEPENDS+=	${PYPKGPREFIX}-standard-aifc>=3.13.0:../../audio/py-standard-aifc
DEPENDS+=	${PYPKGPREFIX}-standard-telnetlib>=3.13.0:../../lang/py-standard-telnetlib
DEPENDS+=	${PYPKGPREFIX}-truststore>=0.10.5:../../security/py-truststore
DEPENDS+=	${PYPKGPREFIX}-typing-extensions>=4.16.0:../../devel/py-typing-extensions
DEPENDS+=	${PYPKGPREFIX}-ulid-transform>=2.2.9:../../devel/py-ulid-transform
DEPENDS+=	${PYPKGPREFIX}-urllib3>=2.0:../../www/py-urllib3
DEPENDS+=	${PYPKGPREFIX}-webrtc-models>=0.3.0:../../net/py-webrtc-models
DEPENDS+=	${PYPKGPREFIX}-yaml>=6.0.5:../../textproc/py-yaml
DEPENDS+=	${PYPKGPREFIX}-yarl>=1.25.1:../../www/py-yarl
DEPENDS+=	${PYPKGPREFIX}-zeroconf>=0.154.1:../../net/py-zeroconf

USE_LANGUAGES=	# none
USE_TOOLS+=	find sort

.include "../../lang/python/wheel.mk"

# Track all Python modules, translations, integration schemas and wheel metadata.
GENERATE_PLIST+=	${ECHO} bin/hass; cd ${DESTDIR:Q}${PREFIX:Q}; \
			${FIND} ${PYSITELIB}/homeassistant ${PYSITELIB}/${_WHEEL_INFODIR} \
			-type f -print | \
			${AWK} '${EARLY_PRINT_PLIST_AWK} { print $$0 }' | ${SORT};

.include "../../mk/bsd.pkg.mk"
