// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <cerrno>
#include <cstdio>
#include <cstring>

#include <rcpputils/thread_name.hpp>
#include <rcutils/allocator.h>
#include <rcutils/process.h>
#include <rcutils/strerror.h>
#include <rmw/init_options.h>
#include <rosidl_runtime_c/string_functions.h>

int main()
{
  auto allocator = rcutils_get_default_allocator();
  char *program = rcutils_get_executable_name(allocator);
  if (!program || !program[0]) {
    return 1;
  }
  allocator.deallocate(program, allocator.state);
  char message[256] = {};
  errno = ENOENT;
  rcutils_strerror(message, sizeof(message));
  if (std::strcmp(message, std::strerror(ENOENT)) != 0) {
    return 2;
  }
  rcpputils::set_thread_name("ros%test");
  if (rcpputils::get_thread_name() != "ros%test") {
    return 3;
  }
  rosidl_runtime_c__String text;
  if (!rosidl_runtime_c__String__init(&text)) {
    return 4;
  }
  const bool ok = rosidl_runtime_c__String__assign(&text, "EmberBSD") &&
    text.size == 8 && std::strcmp(text.data, "EmberBSD") == 0;
  rosidl_runtime_c__String__fini(&text);
  if (!ok || rmw_get_zero_initialized_init_options().implementation_identifier != nullptr) {
    return 5;
  }
  std::puts("CHECK-ROS rcutils rcpputils rosidl_runtime_c rmw");
  return 0;
}
