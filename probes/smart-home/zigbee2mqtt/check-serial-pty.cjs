// SPDX-License-Identifier: BSD-2-Clause
'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');

const moduleDir = process.env.SERIALPORT_MODULE;
const slavePath = process.env.PTY_SLAVE;
const readyPath = process.env.PTY_READY_FILE;
assert(slavePath && readyPath, 'PTY_SLAVE and PTY_READY_FILE must identify a fresh PTY check');
assert(moduleDir, 'SERIALPORT_MODULE must point to the installed bindings-cpp package');

const api = require(path.join(moduleDir, 'dist/index.js'));
const binding = api.autoDetect();
async function timeout(promise, label) {
    let timer;
    try {
        return await Promise.race([
            promise,
            new Promise((_, reject) => {
                timer = setTimeout(() => reject(new Error(label + ': timeout')), 15000);
            }),
        ]);
    } finally {
        clearTimeout(timer);
    }
}

async function receive(port) {
    const input = Buffer.alloc(6);
    let offset = 0;
    while (offset < input.length) {
        const {bytesRead} = await port.read(input, offset, input.length - offset);
        assert.ok(bytesRead > 0, 'serial port closed during input');
        offset += bytesRead;
    }
    return input.toString();
}

async function main() {
    let port;
    try {
        port = await timeout(binding.open({
            path: slavePath,
            baudRate: 9600,
            dataBits: 8,
            stopBits: 1,
            parity: 'none',
            lock: false,
        }), 'serial open');
        const input = timeout(receive(port), 'serial read');
        await fs.writeFile(readyPath, 'ready\n', {flag: 'wx'});
        assert.equal(await input, 'PTY-IN');
        await port.write(Buffer.from('PTY-OUT'));
        console.log('PASS serialport PTY slave received data and sent reply');
    } finally {
        if (port) await timeout(port.close(), 'serial close');
    }
}

main().catch(error => {
    console.error(error);
    process.exitCode = 1;
});
