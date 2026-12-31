# Read the selected host SDK version and build from SystemVersion.plist without invoking Xcode tools.

--- src/3rdparty/chromium/build/config/apple/sdk_info.py.orig
+++ src/3rdparty/chromium/build/config/apple/sdk_info.py
@@ -142,7 +142,16 @@
                           'watchos',
                           'watchsimulator',
                       ])
+  parser.add_argument('--host-sdk', help='SDK root for standalone host tools')
   args = parser.parse_args()
+  if args.host_sdk:
+    path = os.path.join(args.host_sdk, 'System', 'Library', 'CoreServices',
+                        'SystemVersion.plist')
+    with open(path, 'rb') as plist:
+      info = plistlib.load(plist)
+    print('sdk_version="%s"' % info['ProductVersion'])
+    print('sdk_build="%s"' % info['ProductBuildVersion'])
+    return 0
   if args.developer_dir:
     os.environ['DEVELOPER_DIR'] = args.developer_dir
 
