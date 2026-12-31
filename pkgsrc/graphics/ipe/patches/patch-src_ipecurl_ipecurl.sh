$NetBSD$

Use the base shell for the optional LaTeX service helper.

--- src/ipecurl/ipecurl.sh.orig
+++ src/ipecurl/ipecurl.sh
@@ -1,3 +1,3 @@
-#!/bin/bash
+#!/bin/sh
 #
 # Ipe specific version of "latexonline" script by A. Slushnikov:
@@ -14,11 +14,11 @@
 #

-function cleanup {
-    rm $dumpHeaders 2>/dev/null
-    rm $outputFile 2>/dev/null
-    rm $tarball 2>/dev/null
+cleanup() {
+    rm -f -- "$dumpHeaders"
+    rm -f -- "$outputFile"
+    rm -f -- "$tarball"
 }

-function usage {
+usage() {
    echo "Usage: ipecurl ( pdflatex | xelatex | lualatex )
 Run Latex compilation for Ipe using the Latex-Online service.
@@ -26,14 +26,9 @@
 }

-trap cleanup EXIT
+trap cleanup 0

-if (( $# != 1 )); then
+if [ "$#" -ne 1 ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
     usage
     exit 1
-fi
-
-if  [[ ($1 == '-h') || ($1 == '--help') ]]; then
-    usage
-    exit 1;
 fi

@@ -54,9 +49,6 @@
 echo "entering extended mode: using latexonline at '$host'" > ipetemp.log

-if [[ $httpResponse != 2* ]];
-then
-    # if so then output is not pdfFile but plain text one with errors
-    cat $outputFile >> ipetemp.log
-else
-    cp $outputFile ipetemp.pdf
-fi
+case "$httpResponse" in
+    2*) cp "$outputFile" ipetemp.pdf ;;
+    *)  cat "$outputFile" >> ipetemp.log ;;
+esac
