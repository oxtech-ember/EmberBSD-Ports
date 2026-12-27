# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Add only target package roots. Keep the toolchain's host lookup policy.
if(ROS_MODULE_PREFIX AND ROS_PROVIDER_PREFIX)
  list(PREPEND CMAKE_FIND_ROOT_PATH "${ROS_MODULE_PREFIX}" "${ROS_PROVIDER_PREFIX}")
  list(PREPEND CMAKE_PREFIX_PATH "${ROS_MODULE_PREFIX}" "${ROS_PROVIDER_PREFIX}")
endif()
