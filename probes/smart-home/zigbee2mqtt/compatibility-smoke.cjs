// SPDX-License-Identifier: BSD-2-Clause
'use strict';

const assert = require('node:assert/strict');
const {PassThrough} = require('node:stream');
const winston = require('winston');

const stream = new PassThrough();
const logger = winston.createLogger({transports: [new winston.transports.Stream({stream})]});
logger.info('smoke-message');
assert.match(stream.read().toString(), /smoke-message/);

const Ajv = require('ajv');
const validate = new Ajv().compile({$id: 'https://example.invalid/smoke', type: 'boolean'});
assert(validate(true));
assert(!validate(3));

const controller = new AbortController();
let aborted = false;
controller.signal.addEventListener('abort', () => { aborted = true; });
controller.abort();
assert.equal(aborted, true);

const mqttPacket = require('mqtt-packet');
const parser = mqttPacket.parser();
let packetCount = 0;
parser.on('packet', packet => {
    assert.equal(packet.topic, 'sensor/status');
    assert.equal(packet.payload.toString(), 'ready');
    packetCount++;
});
parser.parse(mqttPacket.generate({cmd: 'publish', topic: 'sensor/status', payload: 'ready', qos: 0}));
assert.equal(packetCount, 1);

require('mqtt');
require('worker-timers');
console.log('PASS JavaScript dependency smoke');
