// SPDX-License-Identifier: BSD-2-Clause
// EmberBSD Ports regression, developed with AI assistance.
const assert = require('node:assert/strict');
const path = require('node:path');
const {appFilePath, isAllowedExternalURL, isReceiverWindow} = require(process.argv[2] || path.join(__dirname, '../files/app-paths.cjs'));
const root = '/tmp/dist';
for (const [url,expected] of [
  ['bfapp://./', '/tmp/dist/index.html'],
  ['bfapp://./assets/main.js', '/tmp/dist/assets/main.js'],
  ['bfapp://./..%2fdist-evil/secret', null],
  ['bfapp://./%zz', null], ['bfapp://./%00', null],
  ['bfapp://evil/index.html', null],
]) assert.equal(appFilePath(root,url),expected,url);
for (const url of ['javascript:alert(1)','file:///tmp/x','mailto:test@example.com']) assert.equal(isAllowedExternalURL(url),false,url);
for (const url of ['https://example.com/','http://example.com/']) assert.equal(isAllowedExternalURL(url),true,url);
const receiver = 'bfapp://./components/tabs/receiver-msp/receiver_msp.html';
const frameName = 'receiver_msp';
assert.equal(isReceiverWindow({ url: receiver, frameName }), true);
assert.equal(isReceiverWindow({ url: receiver, frameName: '_blank' }), false);
for (const url of [receiver + '?test', 'bfapp://./index.html', receiver.replace('://./', '://evil/'),
  'https://example.com/', 'file:///tmp/receiver_msp.html']) {
  assert.equal(isReceiverWindow({ url, frameName }), false, url);
}
console.log('PASS app path, receiver window and external URL policy');
