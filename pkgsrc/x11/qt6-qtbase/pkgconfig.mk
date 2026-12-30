# Qt modules install their .pc files below qt6/. Expose only modules
# already present in this consumer's buildlink directory.
.if !defined(QT6_PKGCONFIG_MK)
QT6_PKGCONFIG_MK:=

pre-configure: qt6-pkgconfig
.PHONY: qt6-pkgconfig
qt6-pkgconfig:
	${MKDIR} ${BUILDLINK_DIR}/lib/pkgconfig
	${RUN} for pc in ${BUILDLINK_DIR}/qt6/lib/pkgconfig/*.pc; do \
		${LN} -sf "$$pc" ${BUILDLINK_DIR}/lib/pkgconfig/; \
	done

.endif
