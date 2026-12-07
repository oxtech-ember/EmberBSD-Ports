#!/bin/sh

# Preserve Blink's Worker constructor in the NetBSD Electron renderer.
NODE_OPTIONS="${NODE_OPTIONS:+$NODE_OPTIONS }--experimental-web-worker"
export NODE_OPTIONS

exec "@PREFIX@/bin/electron" "@PREFIX@/lib/losslesscut/app.asar" "$@"
