$NetBSD$

Use the installed Orocos KDL API when FREECAD_USE_EXTERNAL_KDL is enabled.
Keep the bundled implementation available for upstream builds.

--- src/Mod/Robot/App/CMakeLists.txt.orig
+++ src/Mod/Robot/App/CMakeLists.txt
@@ -80,30 +80,12 @@
     )
 endif(FREECAD_USE_PCH)

-# FIXME: The bundled KDL has some extensions which makes it incompatible
-# to an installed KDL. To fix the issue two things must be done:
-# * revert the changes (and look for an alternative)
-# * it must be avoided to include headers of the bundled version if the
-#   installed version is used
-#
-# use external kdl
-#if (FREECAD_USE_EXTERNAL_KDL)
-#  find_library(KDL_LIBRARY orocos-kdl)
-#  find_path(KDL_INCLUDES kdl/kdl.hpp)
-#  if(KDL_LIBRARY)
-#     message(STATUS "Found orocos-kdl: ${KDL_LIBRARY}")
-#  endif()
-#  if(KDL_INCLUDES)
-#     message(STATUS "Found orocus_kdl headers: ${KDL_INCLUDES}")
-#  endif()
-#  if(KDL_LIBRARY AND KDL_INCLUDES)
-#      list(APPEND Robot_LIBS ${KDL_LIBRARY})
-#      include_directories(${KDL_INCLUDES})
-#  else()
-#      message(FATAL_ERROR "Using external orocos-kdl was specified but was not found.")
-#  endif()
-#
-#else(FREECAD_USE_EXTERNAL_KDL)
+# Use the shared Orocos KDL package when requested.
+if (FREECAD_USE_EXTERNAL_KDL)
+  find_package(orocos_kdl 1.5.4 CONFIG REQUIRED)
+  list(APPEND Robot_LIBS ${orocos_kdl_LIBRARIES})
+  target_compile_definitions(Robot PRIVATE FREECAD_USE_EXTERNAL_KDL=1)
+else()
   # here we use the internal supplied kdl
   add_definitions(-DKDL_USE_NEW_TREE_INTERFACE=1)
   FILE( GLOB KDL_SRCS kdl_cp/[^.]*.cpp )
@@ -121,8 +103,8 @@
   )

   SOURCE_GROUP("KDL" FILES ${KDL_SRCS} ${KDL_HPPS} ${UTIL_SRCS} ${UTIL_HPPS} )
+endif()

-#endif(FREECAD_USE_EXTERNAL_KDL)

 SOURCE_GROUP("Python" FILES ${Python_SRCS})
 SOURCE_GROUP("Module" FILES ${Mod_SRCS})

--- src/Mod/Robot/App/PreCompiled.h.orig
+++ src/Mod/Robot/App/PreCompiled.h
@@ -31,19 +31,71 @@
 #include <sstream>

 // kdl_cp
-#include "kdl_cp/chain.hpp"
-#include "kdl_cp/chainfksolverpos_recursive.hpp"
-#include "kdl_cp/chainiksolverpos_nr.hpp"
-#include "kdl_cp/chainiksolverpos_nr_jl.hpp"
-#include "kdl_cp/chainiksolvervel_pinv.hpp"
-#include "kdl_cp/frames_io.hpp"
-#include "kdl_cp/path_line.hpp"
-#include "kdl_cp/path_roundedcomposite.hpp"
-#include "kdl_cp/rotational_interpolation_sa.hpp"
-#include "kdl_cp/trajectory_composite.hpp"
-#include "kdl_cp/trajectory_segment.hpp"
-#include "kdl_cp/utilities/error.h"
-#include "kdl_cp/velocityprofile_trap.hpp"
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chain.hpp>
+#else
+#include "kdl_cp/chain.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chainfksolverpos_recursive.hpp>
+#else
+#include "kdl_cp/chainfksolverpos_recursive.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chainiksolverpos_nr.hpp>
+#else
+#include "kdl_cp/chainiksolverpos_nr.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chainiksolverpos_nr_jl.hpp>
+#else
+#include "kdl_cp/chainiksolverpos_nr_jl.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chainiksolvervel_pinv.hpp>
+#else
+#include "kdl_cp/chainiksolvervel_pinv.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/frames_io.hpp>
+#else
+#include "kdl_cp/frames_io.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/path_line.hpp>
+#else
+#include "kdl_cp/path_line.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/path_roundedcomposite.hpp>
+#else
+#include "kdl_cp/path_roundedcomposite.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/rotational_interpolation_sa.hpp>
+#else
+#include "kdl_cp/rotational_interpolation_sa.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/trajectory_composite.hpp>
+#else
+#include "kdl_cp/trajectory_composite.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/trajectory_segment.hpp>
+#else
+#include "kdl_cp/trajectory_segment.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/utilities/error.h>
+#else
+#include "kdl_cp/utilities/error.h"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/velocityprofile_trap.hpp>
+#else
+#include "kdl_cp/velocityprofile_trap.hpp"
+#endif

 // OCC
 #include <BRepAdaptor_Curve.hxx>

--- src/Mod/Robot/App/Robot6Axis.cpp.orig
+++ src/Mod/Robot/App/Robot6Axis.cpp
@@ -22,9 +22,21 @@
  *                                                                         *
  ***************************************************************************/

-#include "kdl_cp/chainfksolverpos_recursive.hpp"
-#include "kdl_cp/chainiksolverpos_nr_jl.hpp"
-#include "kdl_cp/chainiksolvervel_pinv.hpp"
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chainfksolverpos_recursive.hpp>
+#else
+#include "kdl_cp/chainfksolverpos_recursive.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chainiksolverpos_nr_jl.hpp>
+#else
+#include "kdl_cp/chainiksolverpos_nr_jl.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chainiksolvervel_pinv.hpp>
+#else
+#include "kdl_cp/chainiksolvervel_pinv.hpp"
+#endif

 #include <Base/FileInfo.h>
 #include <Base/Reader.h>

--- src/Mod/Robot/App/Robot6Axis.h.orig
+++ src/Mod/Robot/App/Robot6Axis.h
@@ -24,8 +24,16 @@

 #pragma once

-#include "kdl_cp/chain.hpp"
-#include "kdl_cp/jntarray.hpp"
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chain.hpp>
+#else
+#include "kdl_cp/chain.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/jntarray.hpp>
+#else
+#include "kdl_cp/jntarray.hpp"
+#endif
 #include <Base/Persistence.h>
 #include <Base/Placement.h>
 #include <Mod/Robot/RobotGlobal.h>

--- src/Mod/Robot/App/RobotAlgos.cpp.orig
+++ src/Mod/Robot/App/RobotAlgos.cpp
@@ -22,10 +22,26 @@
  *                                                                         *
  ***************************************************************************/

-#include "kdl_cp/chainfksolverpos_recursive.hpp"
-#include "kdl_cp/chainiksolverpos_nr.hpp"
-#include "kdl_cp/chainiksolvervel_pinv.hpp"
-#include "kdl_cp/frames_io.hpp"
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chainfksolverpos_recursive.hpp>
+#else
+#include "kdl_cp/chainfksolverpos_recursive.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chainiksolverpos_nr.hpp>
+#else
+#include "kdl_cp/chainiksolverpos_nr.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chainiksolvervel_pinv.hpp>
+#else
+#include "kdl_cp/chainiksolvervel_pinv.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/frames_io.hpp>
+#else
+#include "kdl_cp/frames_io.hpp"
+#endif

 
 #include "RobotAlgos.h"

--- src/Mod/Robot/App/RobotAlgos.h.orig
+++ src/Mod/Robot/App/RobotAlgos.h
@@ -24,7 +24,11 @@

 #pragma once

-#include "kdl_cp/frames_io.hpp"
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/frames_io.hpp>
+#else
+#include "kdl_cp/frames_io.hpp"
+#endif
 #include <Base/Placement.h>
 #include <Base/Vector3D.h>
 #include <Mod/Robot/RobotGlobal.h>

--- src/Mod/Robot/App/Trajectory.cpp.orig
+++ src/Mod/Robot/App/Trajectory.cpp
@@ -25,13 +25,41 @@

 #include <memory>

-#include "kdl_cp/path_line.hpp"
-#include "kdl_cp/path_roundedcomposite.hpp"
-#include "kdl_cp/rotational_interpolation_sa.hpp"
-#include "kdl_cp/trajectory_composite.hpp"
-#include "kdl_cp/trajectory_segment.hpp"
-#include "kdl_cp/utilities/error.h"
-#include "kdl_cp/velocityprofile_trap.hpp"
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/path_line.hpp>
+#else
+#include "kdl_cp/path_line.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/path_roundedcomposite.hpp>
+#else
+#include "kdl_cp/path_roundedcomposite.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/rotational_interpolation_sa.hpp>
+#else
+#include "kdl_cp/rotational_interpolation_sa.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/trajectory_composite.hpp>
+#else
+#include "kdl_cp/trajectory_composite.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/trajectory_segment.hpp>
+#else
+#include "kdl_cp/trajectory_segment.hpp"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/utilities/error.h>
+#else
+#include "kdl_cp/utilities/error.h"
+#endif
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/velocityprofile_trap.hpp>
+#else
+#include "kdl_cp/velocityprofile_trap.hpp"
+#endif

 #include <Base/Exception.h>
 #include <Base/Reader.h>

--- src/Mod/Robot/App/Waypoint.cpp.orig
+++ src/Mod/Robot/App/Waypoint.cpp
@@ -22,7 +22,11 @@
  *                                                                         *
  ***************************************************************************/

-#include "kdl_cp/chain.hpp"
+#if defined(FREECAD_USE_EXTERNAL_KDL)
+#include <kdl/chain.hpp>
+#else
+#include "kdl_cp/chain.hpp"
+#endif

 
 #include <Base/Reader.h>

