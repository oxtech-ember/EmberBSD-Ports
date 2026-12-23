BUILDLINK_TREE+= vtk

.if !defined(VTK_BUILDLINK3_MK)
VTK_BUILDLINK3_MK=

BUILDLINK_API_DEPENDS.vtk+= vtk>=9.7.3
BUILDLINK_PKGSRCDIR.vtk?= ../../graphics/vtk

# The VTK CMake import checks its target programs even for library users.
BUILDLINK_FILES.vtk+= bin/vtk*
BUILDLINK_FILES.vtk+= lib/python*/site-packages/vtkmodules/*.so

# Consumers import these providers from the CMake module targets.
.include "../../devel/token/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../math/exprtk/buildlink3.mk"
.include "../../math/fast_float/buildlink3.mk"
.include "../../textproc/PEGTL/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../textproc/pugixml/buildlink3.mk"
.include "../../textproc/scnlib/buildlink3.mk"
.include "../../cad/verdict/buildlink3.mk"
.include "../../textproc/utf8-cpp/buildlink3.mk"
.endif

BUILDLINK_TREE+= -vtk
