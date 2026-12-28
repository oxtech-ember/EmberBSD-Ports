# Origin: EmberBSD contributors (AI-assisted).

Use MeteorJSON for the optional orjson codec and mixin. Keep the public API.

--- mashumaro/mixins/orjson.pyi.orig
+++ mashumaro/mixins/orjson.pyi
@@ -1,7 +1,7 @@
 from collections.abc import Callable
 from typing import Any, TypeAlias, final
 
-import orjson
+import meteorjson as orjson
 from typing_extensions import Self
 
 from mashumaro.dialect import Dialect
