# Origin: EmberBSD contributors (AI-assisted).

Use MeteorJSON for the optional orjson codec and mixin. Keep the public API.

--- mashumaro/mixins/orjson.py.orig
+++ mashumaro/mixins/orjson.py
@@ -4,7 +4,7 @@
 from typing import Any, final
 from uuid import UUID
 
-import orjson
+import meteorjson as orjson
 from typing_extensions import Self
 
 from mashumaro.core.helpers import ConfigValue
