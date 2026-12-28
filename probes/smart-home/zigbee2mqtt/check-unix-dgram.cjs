// SPDX-License-Identifier: BSD-2-Clause
'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const moduleDir = process.env.UNIX_DGRAM_MODULE;
assert(moduleDir, 'UNIX_DGRAM_MODULE must point to the installed unix-dgram package');
const unix = require(path.join(moduleDir, 'lib/unix_dgram.js'));
const root = fs.mkdtempSync(path.join(os.tmpdir(), 'unix-dgram-smoke-'));
const serverPath = path.join(root, 'server.sock');
const missingPath = path.join(root, 'missing.sock');
const timeout = (promise, label) => Promise.race([
    promise,
    new Promise((_, reject) => setTimeout(() => reject(new Error(label + ': timeout')), 3000)),
]);

async function main() {
    const server = unix.createSocket('unix_dgram');
    const client = unix.createSocket('unix_dgram');
    try {
        const received = new Promise((resolve, reject) => {
            server.once('error', reject);
            server.once('message', (message, info) => resolve({message, info}));
        });
        const listening = new Promise((resolve, reject) => {
            server.once('listening', resolve);
            server.once('error', reject);
        });
        server.bind(serverPath);
        await timeout(listening, 'server bind');
        const sent = new Promise((resolve, reject) => {
            client.send(Buffer.from('SMOKE-PING'), 0, 10, serverPath,
                error => error ? reject(error) : resolve());
        });
        await timeout(sent, 'datagram send');
        const result = await timeout(received, 'datagram receive');
        assert.equal(result.message.toString(), 'SMOKE-PING');
        assert.equal(result.info.size, 10);

        const failedSend = new Promise(resolve => {
            client.send(Buffer.from('NO-SOCKET'), 0, 9, missingPath, error => resolve(error));
        });
        const sendError = await timeout(failedSend, 'missing-socket send');
        assert(sendError instanceof Error, 'send to a missing socket must report an error');
        assert(sendError.code !== undefined || sendError.errno !== undefined,
            'send error must retain its system error code');
        console.log('PASS unix-dgram round trip and missing-path error');
    } finally {
        for (const socket of [client, server]) {
            try { socket.close(); } catch (_) {}
        }
        try { fs.unlinkSync(serverPath); } catch (_) {}
        try { fs.rmSync(root, {recursive: true, force: true}); } catch (_) {}
    }
}

main().catch(error => {
    console.error(error);
    process.exitCode = 1;
});
