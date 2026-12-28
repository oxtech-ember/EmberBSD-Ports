# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Local HTTP, automation, recorder, and MQTT checks for test-ha.sh."""

import asyncio
import json
import os
from pathlib import Path
import queue
import secrets
import sqlite3
import sys
import threading

import aiohttp

BASE = os.environ["HA_PROBE_BASE"]
CONFIG = Path(os.environ["HA_PROBE_CONFIG"])
TOKEN_PATH = Path(os.environ["HA_PROBE_TOKEN"])
TIMEOUT = aiohttp.ClientTimeout(total=60)


class ProbeFailure(Exception):
    """A check failed without including response data or credentials."""


async def call(session, method, path, *, token=None, json_data=None, form=None, expected=200):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        async with session.request(
            method, BASE + path, headers=headers, json=json_data, data=form
        ) as response:
            status = response.status
            body = await response.read()
    except TimeoutError as exc:
        raise ProbeFailure(f"{method} {path} timed out") from exc
    if status != expected:
        raise ProbeFailure(f"{method} {path}: HTTP {status}, expected {expected}")
    if not body:
        return None
    try:
        return json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return body.decode("utf-8", "replace")


async def wait_ready(session):
    process = int(os.environ["HA_PROBE_PID"])
    deadline = asyncio.get_running_loop().time() + 180
    while asyncio.get_running_loop().time() < deadline:
        try:
            os.kill(process, 0)
        except ProcessLookupError as exc:
            raise ProbeFailure("Home Assistant exited before HTTP startup") from exc
        try:
            async with session.get(BASE + "/api/onboarding", timeout=5) as response:
                if response.status == 200:
                    return
        except (aiohttp.ClientError, TimeoutError):
            pass
        await asyncio.sleep(1)
    raise ProbeFailure("HTTP API did not become ready")


async def get_token(session):
    steps = await call(session, "GET", "/api/onboarding")
    if not isinstance(steps, list) or not any(step.get("step") == "user" for step in steps):
        raise ProbeFailure("initial onboarding status missing")
    if any(step.get("done") for step in steps):
        raise ProbeFailure("temporary config was not fresh")
    client_id = BASE + "/"
    user = {
        "name": "EmberBSD probe",
        "username": "emberbsd-probe",
        "password": secrets.token_urlsafe(24),
        "client_id": client_id,
        "language": "en",
    }
    result = await call(session, "POST", "/api/onboarding/users", json_data=user)
    code = result.get("auth_code") if isinstance(result, dict) else None
    if not code:
        raise ProbeFailure("onboarding user step did not return an auth code")
    token_result = await call(
        session,
        "POST",
        "/auth/token",
        form={"grant_type": "authorization_code", "code": code, "client_id": client_id},
    )
    token = token_result.get("access_token") if isinstance(token_result, dict) else None
    if not token:
        raise ProbeFailure("authorization code exchange failed")
    TOKEN_PATH.write_text(token, encoding="ascii")
    TOKEN_PATH.chmod(0o600)
    return token


async def wait_running(session, token):
    deadline = asyncio.get_running_loop().time() + 180
    while asyncio.get_running_loop().time() < deadline:
        status = await call(session, "GET", "/api/core/state", token=token)
        if status.get("state") == "RUNNING":
            return
        await asyncio.sleep(1)
    raise ProbeFailure("Home Assistant did not finish startup")


async def receive(ws, stage, timeout=30):
    try:
        return await ws.receive_json(timeout=timeout)
    except TimeoutError as exc:
        raise ProbeFailure(f"WebSocket timeout at {stage}") from exc


async def check_web_api_and_automation(session, token):
    page = await call(session, "GET", "/")
    if not isinstance(page, str) or "<html" not in page.lower():
        raise ProbeFailure("frontend did not return HTML")
    await call(session, "GET", "/api/config", expected=401)
    config = await call(session, "GET", "/api/config", token=token)
    if not isinstance(config, dict):
        raise ProbeFailure("authenticated API config response is invalid")
    status = await call(session, "GET", "/api/", token=token)
    if not isinstance(status, dict) or status.get("message") != "API running.":
        raise ProbeFailure("API status response is invalid")

    states = await call(session, "GET", "/api/states", token=token)
    if not any(
        item.get("entity_id", "").startswith("automation.")
        and item.get("state") == "on"
        and item.get("attributes", {}).get("id") == "emberbsd_ha_probe"
        for item in states
    ):
        raise ProbeFailure("the automation fixture is not active")
    print("CHECK-OK-HA-RULE", flush=True)
    async with session.ws_connect(BASE + "/api/websocket", heartbeat=20) as ws:
        hello = await receive(ws, "greeting")
        if hello.get("type") != "auth_required":
            raise ProbeFailure("WebSocket auth challenge missing")
        await ws.send_json({"type": "auth", "access_token": token})
        auth = await receive(ws, "authentication")
        if auth.get("type") != "auth_ok":
            raise ProbeFailure("WebSocket authentication failed")
        await ws.send_json(
            {"id": 1, "type": "subscribe_events", "event_type": "emberbsd_ha_probe_action"}
        )
        subscribed = await receive(ws, "subscription")
        if subscribed.get("type") != "result" or not subscribed.get("success"):
            raise ProbeFailure("WebSocket event subscription failed")
        await call(
            session,
            "POST",
            "/api/events/emberbsd_ha_probe",
            token=token,
            json_data={"marker": "fixture"},
        )
        deadline = asyncio.get_running_loop().time() + 20
        while asyncio.get_running_loop().time() < deadline:
            message = await receive(
                ws, "automation event", timeout=max(1, deadline - asyncio.get_running_loop().time())
            )
            if message.get("type") == "ping":
                await ws.send_json({"type": "pong", "id": message.get("id")})
                continue
            event = message.get("event", {})
            if (
                message.get("type") == "event"
                and event.get("event_type") == "emberbsd_ha_probe_action"
                and event.get("data", {}).get("marker") == "fixture"
            ):
                break
        else:
            raise ProbeFailure("automation did not fire its marker event")

    await call(
        session,
        "POST",
        "/api/states/sensor.emberbsd_ha_probe",
        token=token,
        json_data={"state": "ready", "attributes": {"friendly_name": "EmberBSD probe"}},
        expected=201,
    )
    state = await call(session, "GET", "/api/states/sensor.emberbsd_ha_probe", token=token)
    if state.get("state") != "ready":
        raise ProbeFailure("state API did not retain probe state")


async def check_mqtt(session, token):
    from paho.mqtt import client as mqtt

    flow = await call(
        session,
        "POST",
        "/api/config/config_entries/flow",
        token=token,
        json_data={"handler": "mqtt"},
    )
    flow_id = flow.get("flow_id") if isinstance(flow, dict) else None
    if not flow_id or flow.get("step_id") != "broker":
        raise ProbeFailure("MQTT UI flow did not reach broker setup")
    print("CHECK-OK-HA-MQTT-FORM", flush=True)
    flow_result = await call(
        session,
        "POST",
        "/api/config/config_entries/flow/" + flow_id,
        token=token,
        json_data={
            "broker": "127.0.0.1",
            "port": int(os.environ["HA_PROBE_MQTT_PORT"]),
            "protocol": "5",
            "other_settings": {
                # The disposable broker listens on a plain loopback socket.
                "set_ca_cert": "off",
                "set_client_cert": False,
                "transport": "tcp",
            },
        },
    )
    if not isinstance(flow_result, dict) or flow_result.get("type") != "create_entry":
        errors = flow_result.get("errors", {}) if isinstance(flow_result, dict) else {}
        code = errors.get("base", "") if isinstance(errors, dict) else ""
        if not isinstance(code, str) or not code.isidentifier():
            code = "unexpected_response"
        raise ProbeFailure(f"MQTT setup failed ({code})")

    print("CHECK-OK-HA-MQTT-ENTRY", flush=True)
    received = queue.Queue()
    connected = threading.Event()
    subscribed = threading.Event()
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="emberbsd-ha-probe")
    client.on_connect = lambda _c, _u, _f, reason, _p: connected.set() if reason == 0 else None
    client.on_subscribe = lambda *_args: subscribed.set()
    client.on_message = lambda _c, _u, message: received.put(message.payload)
    port = int(os.environ["HA_PROBE_MQTT_PORT"])
    try:
        client.connect("127.0.0.1", port, 30)
        client.loop_start()
        if not connected.wait(10):
            raise ProbeFailure("probe MQTT client did not connect")
        client.subscribe("emberbsd/ha-probe", qos=0)
        if not subscribed.wait(10):
            raise ProbeFailure("probe MQTT subscription failed")

        services = None
        for _ in range(30):
            services = await call(session, "GET", "/api/services", token=token)
            if any(
                item.get("domain") == "mqtt"
                and "publish" in item.get("services", {})
                for item in services
            ):
                break
            await asyncio.sleep(1)
        else:
            raise ProbeFailure("MQTT publish service did not become available")
        await call(
            session,
            "POST",
            "/api/services/mqtt/publish",
            token=token,
            json_data={"topic": "emberbsd/ha-probe", "payload": "ready", "qos": 0},
        )
        try:
            payload = await asyncio.to_thread(received.get, True, 15)
        except queue.Empty as exc:
            raise ProbeFailure("MQTT publish did not reach the local broker") from exc
        if payload != b"ready":
            raise ProbeFailure("MQTT broker returned an unexpected payload")
        print("CHECK-OK-HA-MQTT")
    finally:
        client.disconnect()
        client.loop_stop()


async def first_run():
    async with aiohttp.ClientSession(timeout=TIMEOUT) as session:
        await wait_ready(session)
        print("CHECK-OK-HA-HTTP", flush=True)
        token = await get_token(session)
        print("CHECK-OK-HA-AUTH", flush=True)
        await wait_running(session, token)
        await check_web_api_and_automation(session, token)
        await check_mqtt(session, token)
    print("CHECK-OK-HA-HTTP-ONBOARDING-AUTOMATION")


def check_database():
    database = CONFIG / "home-assistant_v2.db"
    if not database.is_file():
        raise ProbeFailure("SQLite recorder file is missing")
    with sqlite3.connect(database, timeout=10) as connection:
        if connection.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise ProbeFailure("SQLite integrity check failed")
        tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"states", "states_meta", "events"}.issubset(tables):
            raise ProbeFailure("SQLite recorder schema is incomplete")
        count = connection.execute(
            "SELECT COUNT(*) FROM states JOIN states_meta USING(metadata_id) WHERE states_meta.entity_id = ? AND state = 'ready'",
            ("sensor.emberbsd_ha_probe",),
        ).fetchone()[0]
        if not count:
            raise ProbeFailure("SQLite did not retain the probe state")
    print("CHECK-OK-HA-SQLITE")


async def after_restart():
    if not TOKEN_PATH.is_file():
        raise ProbeFailure("temporary access token is missing")
    token = TOKEN_PATH.read_text(encoding="ascii").strip()
    async with aiohttp.ClientSession(timeout=TIMEOUT) as session:
        await wait_ready(session)
        await wait_running(session, token)
        # A state set by the REST API has no integration to recreate the entity.
        # Check the saved state in the recorder and the same user on the new process.
        config = await call(session, "GET", "/api/config", token=token)
        if not isinstance(config, dict) or "recorder" not in config.get("components", []):
            raise ProbeFailure("recorder or user session missing after restart")
        page = await call(session, "GET", "/")
        if not isinstance(page, str) or "<html" not in page.lower():
            raise ProbeFailure("frontend did not return HTML after restart")
    print("CHECK-OK-HA-RESTART")


async def main(mode):
    if mode == "first":
        await first_run()
    elif mode == "restart":
        await after_restart()
    elif mode == "database":
        check_database()
    else:
        raise ProbeFailure("invalid probe mode")


if __name__ == "__main__":
    try:
        asyncio.run(main(sys.argv[1]))
    except ProbeFailure as err:
        print("HA probe failed - " + str(err), file=sys.stderr)
        raise SystemExit(1)
    except Exception as err:
        print("HA probe failed - " + type(err).__name__, file=sys.stderr)
        raise SystemExit(1)
