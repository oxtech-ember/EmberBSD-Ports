# Origin: EmberBSD contributors (AI-assisted).

Arm the poller before the second nonblocking read. Cancel a redundant waiter.

--- dist/poller.js.orig
+++ dist/poller.js
@@ -51,6 +51,7 @@
      * @returns {Poller} returns itself
      */
     once(event, callback) {
+        const listener = super.once(event, callback);
         switch (event) {
             case 'readable':
                 this.poll(exports.EVENTS.UV_READABLE);
@@ -62,7 +63,7 @@
                 this.poll(exports.EVENTS.UV_DISCONNECT);
                 break;
         }
-        return super.once(event, callback);
+        return listener;
     }
     /**
      * Ask the bindings to listen for an event, it is recommend to use `.once()` for easy use
--- dist/unix-read.js.orig
+++ dist/unix-read.js
@@ -10,37 +10,45 @@
 const debug_1 = __importDefault(require("debug"));
 const logger = (0, debug_1.default)('serialport/bindings-cpp/unixRead');
 const readAsync = (0, util_1.promisify)(fs_1.read);
-const readable = (binding) => {
-    return new Promise((resolve, reject) => {
-        if (!binding.poller) {
-            throw new Error('No poller on bindings');
-        }
-        binding.poller.once('readable', err => (err ? reject(err) : resolve()));
-    });
-};
 const unixRead = async ({ binding, buffer, offset, length, fsReadAsync = readAsync, }) => {
     logger('Starting read');
     if (!binding.isOpen || !binding.fd) {
         throw new errors_1.BindingsError('Port is not open', { canceled: true });
     }
+    async function read() {
+        if (!binding.isOpen) {
+            throw new errors_1.BindingsError('Port is not open', { canceled: true });
+        }
+        try {
+            return (await fsReadAsync(binding.fd, buffer, offset, length, null)).bytesRead;
+        } catch (err) {
+            if (err.code === 'EAGAIN' || err.code === 'EWOULDBLOCK') return 0;
+            if (err.code === 'EINTR') return read();
+            throw err;
+        }
+    }
     try {
-        const { bytesRead } = await fsReadAsync(binding.fd, buffer, offset, length, null);
-        if (bytesRead === 0) {
-            return (0, exports.unixRead)({ binding, buffer, offset, length, fsReadAsync });
+        let bytesRead = await read();
+        while (!bytesRead) {
+            const poller = binding.poller;
+            if (!poller) throw new errors_1.BindingsError('Port closed', { canceled: true });
+            let listener;
+            const ready = new Promise(resolve => { listener = resolve; });
+            try {
+                // Arm first. Input can arrive between the first read and registration.
+                poller.once('readable', listener);
+                bytesRead = await read();
+                if (bytesRead) break;
+                const error = await ready;
+                if (error) throw error;
+            } finally {
+                poller.removeListener('readable', listener);
+            }
+            bytesRead = await read();
         }
         logger('Finished read', bytesRead, 'bytes');
         return { bytesRead, buffer };
-    }
-    catch (err) {
-        logger('read error', err);
-        if (err.code === 'EAGAIN' || err.code === 'EWOULDBLOCK' || err.code === 'EINTR') {
-            if (!binding.isOpen) {
-                throw new errors_1.BindingsError('Port is not open', { canceled: true });
-            }
-            logger('waiting for readable because of code:', err.code);
-            await readable(binding);
-            return (0, exports.unixRead)({ binding, buffer, offset, length, fsReadAsync });
-        }
+    } catch (err) {
         const disconnectError = err.code === 'EBADF' || // Bad file number means we got closed
             err.code === 'ENXIO' || // No such device or address probably usb disconnect
             err.code === 'UNKNOWN' ||
