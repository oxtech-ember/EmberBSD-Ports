BUILDLINK_TREE+= mcap-cpp

.if !defined(MCAP_CPP_BUILDLINK3_MK)
MCAP_CPP_BUILDLINK3_MK=

BUILDLINK_API_DEPENDS.mcap-cpp+= mcap-cpp>=2.2.0
BUILDLINK_PKGSRCDIR.mcap-cpp?= ../../local-robotics/mcap-cpp

# mcapConfig.cmake resolves both compression libraries with pkg-config.
USE_TOOLS+= pkg-config
.include "../../archivers/lz4/buildlink3.mk"
.include "../../archivers/zstd/buildlink3.mk"
.endif

BUILDLINK_TREE+= -mcap-cpp
