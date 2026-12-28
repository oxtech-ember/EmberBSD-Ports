# Origin: EmberBSD contributors (AI-assisted).

Use MeteorJSON for the optional orjson codec and mixin. Keep the public API.

--- mashumaro/codecs/orjson.py.orig
+++ mashumaro/codecs/orjson.py
@@ -1,6 +1,6 @@
 from typing import Generic, TypeVar, final
 
-import orjson
+import meteorjson as orjson
 from typing_extensions import TypeForm
 
 from mashumaro.codecs._builder import CodecCodeBuilder
