$NetBSD$

Pass numeric group indexes to Boost.Regex.

--- src/SMESH/src/SMESHUtils/SMESH_MGLicenseKeyGen.cxx.orig
+++ src/SMESH/src/SMESHUtils/SMESH_MGLicenseKeyGen.cxx
@@ -213,7 +213,7 @@
       libraryFile._isURL = false;
       if ( boost::regex_match( libraryFile._name, matchResult, urlRegex ))
-        libraryFile._isURL = ( !matchResult.str( SCHEME    ).empty() &&
-                              !matchResult.str( AUTHORITY ).empty() &&
-                              !matchResult.str( PATH      ).empty() );
+        libraryFile._isURL = ( !matchResult.str(static_cast<int>(SCHEME)).empty() &&
+                              !matchResult.str(static_cast<int>(AUTHORITY)).empty() &&
+                              !matchResult.str(static_cast<int>(PATH)).empty() );
     }
     if(libraryFile._isURL)
@@ -227,7 +227,7 @@
       libraryFile._isURL = false;
       if ( boost::regex_match( libraryFile._name, matchResult, urlRegex ))
-        libraryFile._isURL = ( !matchResult.str( HOST ).empty() &&
-                              !matchResult.str( PORT ).empty() &&
-                              !matchResult.str( PATH ).empty() );
+        libraryFile._isURL = ( !matchResult.str(static_cast<int>(HOST)).empty() &&
+                              !matchResult.str(static_cast<int>(PORT)).empty() &&
+                              !matchResult.str(static_cast<int>(PATH)).empty() );
     }
     return libraryFile._isURL;
