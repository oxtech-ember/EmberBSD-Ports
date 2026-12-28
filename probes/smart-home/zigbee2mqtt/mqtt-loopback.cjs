// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
'use strict';
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const {writeFile} = require('node:fs/promises');
const {createServer} = require('node:net');
const path = require('node:path');
const {setTimeout: delay} = require('node:timers/promises');
const mqtt = require('mqtt');

async function test() {
    const [brokerPath, directory] = process.argv.slice(2);
    assert(path.isAbsolute(directory) && path.isAbsolute(brokerPath));
    const probe = createServer();
    probe.listen(0, '127.0.0.1');
    await once(probe, 'listening');
    const port = probe.address().port;
    await new Promise(resolve => probe.close(resolve));
    const config = path.join(directory, 'mosquitto.conf');
    await writeFile(config, `listener ${port} 127.0.0.1\nallow_anonymous true\n`, {flag: 'wx'});
    const broker = spawn(brokerPath, ['-c', config], {stdio: ['ignore', 'ignore', 'inherit']});
    await once(broker, 'spawn');
    const exit = once(broker, 'exit');
    let client;
    try {
        for (let tries = 0; tries < 50; ++tries) {
            assert.equal(broker.exitCode, null, 'Mosquitto exited before connection');
            try {
                client = await mqtt.connectAsync(`mqtt://127.0.0.1:${port}`, {
                    connectTimeout: 3000, reconnectPeriod: 0, protocolVersion: 5,
                });
                break;
            } catch (err) {
                if (err.code !== 'ECONNREFUSED') throw err;
                await delay(100);
            }
        }
        assert(client, 'Mosquitto did not accept the loopback connection');
        const topic = 'zigbee2mqtt/virtual-sensor';
        const payload = '{"temperature":23.4}';
        const [sub] = await client.subscribeAsync(topic, {qos: 1});
        assert.equal(sub.qos, 1);
        const received = once(client, 'message', {signal: AbortSignal.timeout(10000)});
        const [[name, value, packet]] = await Promise.all([
            received, client.publishAsync(topic, payload, {qos: 1}),
        ]);
        assert.equal(name, topic);
        assert.equal(value.toString(), payload);
        assert.equal(packet.qos, 1);
        console.log('PASS MQTT 5 publish and subscribe at QoS 1');
    } finally {
        if (client) client.end(true);
        broker.kill('SIGTERM');
        await exit;
    }
}
test().catch(err => { console.error(err); process.exitCode = 1; });
