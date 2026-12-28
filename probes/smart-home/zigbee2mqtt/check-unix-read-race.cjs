// SPDX-License-Identifier: BSD-2-Clause
'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const {EventEmitter} = require('node:events');
const path = require('node:path');

const source = fs.readFileSync(path.join(process.argv[2], 'dist/unix-read.js'), 'utf8');
const exported = {};
const context = {
    exports: exported,
    require(name) {
        if (name === 'util') return {promisify: fn => fn};
        if (name === 'fs') return {read() { throw new Error('unexpected default read'); }};
        if (name === './errors') return {BindingsError: class BindingsError extends Error {}};
        if (name === 'debug') return () => () => {};
        throw new Error(`unexpected import ${name}`);
    },
    console,
};
vm.runInNewContext(source, context, {filename: 'unix-read.js'});

function eagain() {
    const error = new Error('would block');
    error.code = 'EAGAIN';
    return error;
}

async function run() {
    const buffer = Buffer.alloc(6);
    let reads = 0;
    const immediate = new EventEmitter();
    immediate.once = function (event, listener) {
        EventEmitter.prototype.once.call(this, event, listener);
        this.emit(event, null); // readiness is already present when the waiter is armed
        return this;
    };
    const first = await exported.unixRead({
        binding: {isOpen: true, fd: 7, poller: immediate}, buffer, offset: 0, length: 6,
        fsReadAsync: async (_fd, target) => {
            reads++;
            if (reads === 1) throw eagain();
            target.write('PTY-IN');
            return {bytesRead: 6};
        },
    });
    assert.equal(first.buffer.toString(), 'PTY-IN');
    assert.equal(reads, 2);
    assert.equal(immediate.listenerCount('readable'), 0);

    reads = 0;
    const later = new EventEmitter();
    const secondBuffer = Buffer.alloc(6);
    const second = exported.unixRead({
        binding: {isOpen: true, fd: 8, poller: later}, buffer: secondBuffer, offset: 0, length: 6,
        fsReadAsync: async (_fd, target) => {
            reads++;
            if (reads < 3) throw eagain();
            target.write('PTY-IN');
            return {bytesRead: 6};
        },
    });
    setImmediate(() => later.emit('readable', null));
    assert.equal((await second).buffer.toString(), 'PTY-IN');
    assert.equal(reads, 3);
    let attempts = 0;
    const quiet = new EventEmitter();
    const recovered = await exported.unixRead({
        binding: {isOpen: true, fd: 8, poller: quiet}, buffer, offset: 0, length: 6,
        fsReadAsync: async () => {
            if (++attempts === 1) throw eagain();
            return {bytesRead: 6};
        },
    });
    assert.equal(recovered.bytesRead, 6);
    assert.equal(quiet.listenerCount('readable'), 0);
    console.log('PASS EAGAIN handoff: ready-before-retry and ready-after-retry');
}

const deadline = setTimeout(() => { throw new Error('lost read notification'); }, 3000);
run().then(() => clearTimeout(deadline)).catch(error => {
    console.error(error);
    process.exitCode = 1;
});
