include(CMakeFindDependencyMacro)
find_dependency(Eigen3 5 CONFIG)
find_dependency(OpenCV 5 COMPONENTS core imgproc imgcodecs features calib geometry video)
find_dependency(Boost CONFIG COMPONENTS filesystem thread date_time)
find_dependency(Ceres 2.2 CONFIG)

get_filename_component(_openvins_prefix "${CMAKE_CURRENT_LIST_DIR}/../../.." ABSOLUTE)
if(NOT TARGET OpenVINS::OpenVINS)
  add_library(OpenVINS::OpenVINS SHARED IMPORTED)
  set_target_properties(OpenVINS::OpenVINS PROPERTIES
    IMPORTED_LOCATION "${_openvins_prefix}/lib/libov_msckf_lib.so"
    INTERFACE_INCLUDE_DIRECTORIES "${_openvins_prefix}/include/open_vins"
    INTERFACE_COMPILE_FEATURES cxx_std_17
    INTERFACE_COMPILE_DEFINITIONS "ROS_AVAILABLE=0;ENABLE_ARUCO_TAGS=0"
    INTERFACE_LINK_LIBRARIES "Eigen3::Eigen;Ceres::ceres;Boost::filesystem;Boost::thread;Boost::date_time;${OpenCV_LIBS}")
endif()
