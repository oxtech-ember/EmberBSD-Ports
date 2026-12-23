$NetBSD$

Identify the NetBSD frontend separately.

--- frontend/utility/CrashHandler.hpp.orig
+++ frontend/utility/CrashHandler.hpp
@@ -31,5 +31,5 @@
 namespace OBS {

-enum class PlatformType { InvalidPlatform, Windows, macOS, Linux, FreeBSD };
+enum class PlatformType { InvalidPlatform, Windows, macOS, Linux, FreeBSD, NetBSD };

 using Clock = std::chrono::system_clock;
