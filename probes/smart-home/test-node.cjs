// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
// Run with the target Node.js after you install the runtime and headers.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');
const root = path.resolve(path.dirname(process.execPath), '..');
const file = path.join(root, 'include', 'node', 'config.gypi');
const data = fs.readFileSync(file, 'utf8').replace(/^#.*\n/, '');
const config = JSON.parse(data);
assert.equal(config.variables.target_arch, process.arch);
assert.equal(process.config.variables.target_arch, process.arch);
assert.equal(config.variables.node_module_version, process.config.variables.node_module_version);
for (const cfg of [config, process.config]) {
  assert.equal(cfg.make_global_settings, undefined);
  assert.equal(cfg.variables.ember_host_runtime_inputs, undefined);
  assert.equal(cfg.variables.ember_host_runtime_prefix, undefined);
  assert.doesNotMatch(JSON.stringify(cfg), /\/(?:Users|home|Volumes)\/|\/opt\/emberbsd\/|\/work\.NetBSD-/);
}
const dataBuffer = Buffer.from('EmberBSD');
assert.deepEqual(zlib.gunzipSync(zlib.gzipSync(dataBuffer)), dataBuffer);
console.log('CHECK-OK-NODE', process.platform, process.arch, process.version);
