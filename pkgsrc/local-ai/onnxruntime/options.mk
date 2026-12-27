# SPDX-License-Identifier: MIT
# Origin: EmberBSD (AI-assisted).
PKG_OPTIONS_VAR=	PKG_OPTIONS.onnxruntime
PKG_SUPPORTED_OPTIONS=	webgpu
PKG_SUGGESTED_OPTIONS=	webgpu

.include "../../mk/bsd.options.mk"

.if !empty(PKG_OPTIONS:Mwebgpu)
CMAKE_CONFIGURE_ARGS+=	-Donnxruntime_USE_WEBGPU=ON
CMAKE_CONFIGURE_ARGS+=	-Donnxruntime_USE_EP_API_ADAPTERS=ON
CMAKE_CONFIGURE_ARGS+=	-Donnxruntime_ENABLE_DAWN_BACKEND_VULKAN=ON
CMAKE_CONFIGURE_ARGS+=	-Donnxruntime_ENABLE_DAWN_BACKEND_D3D12=OFF
# Core WebGPU llm ops reuse contrib::webgpu sources (e.g. RotaryEmbedding).
CMAKE_CONFIGURE_ARGS+=	-Donnxruntime_DISABLE_CONTRIB_OPS=OFF
BUILD_TARGET+=		onnxruntime_providers_webgpu
PLIST.webgpu=		yes
.include "../../graphics/dawn/buildlink3.mk"
.endif
