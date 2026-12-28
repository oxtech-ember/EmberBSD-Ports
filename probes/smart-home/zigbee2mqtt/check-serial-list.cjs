// SPDX-License-Identifier: BSD-2-Clause
'use strict';

const assert = require('node:assert/strict');
const path = require('node:path');

const moduleDir = process.env.SERIALPORT_MODULE;
assert(moduleDir, 'SERIALPORT_MODULE must point to the installed bindings-cpp package');
const api = require(path.join(moduleDir, 'dist/index.js'));
const binding = api.autoDetect();
assert.equal(typeof binding.list, 'function', 'selected binding must expose list()');

const timer = setTimeout(() => {
    console.error('serialport list(): timeout');
    process.exit(1);
}, 5000);
binding.list().then(ports => {
    assert(Array.isArray(ports), 'list() must resolve to an array');
    assert(ports.every(port => typeof port.path === 'string'), 'every port needs a path');
    console.log('PASS serialport list(): ' + ports.length + ' path(s), no port opened');
}).catch(error => {
    console.error(error);
    process.exitCode = 1;
}).finally(() => clearTimeout(timer));
