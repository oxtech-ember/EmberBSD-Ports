# Home Assistant Core source probe

Use the [Ports recipe](../../pkgsrc/local-homeautomation/home-assistant/) for the current target package.
The [source manifest](sources/) fixes the inputs for this standalone check.

For the installed service, use the [target check](home-assistant/README.md).
The procedure below inspects the original archive from
[sources/home-assistant.tsv](sources/home-assistant.tsv).
Use the interpreter required by this source manifest only for the inventory.

## Dependency preparation

`pyproject.toml` alone does not close this application's default runtime.
Bootstrap loads entity platforms even when they have no explicit YAML entry.
The upstream-generated `requirements.txt` and component manifests also matter.
The source inventory includes the UI/API, MQTT, automations, recorder/history,
OTBR, and 45 upstream entity platforms with their declared dependencies.
The inventory includes the stream imports and the Supervisor API client.
The probe does not install or activate a Linux Supervisor.

```sh
node home-assistant-profile.mjs /absolute/prepared-ha/source /absolute/new-profile
cd /absolute/prepared-ha/source
uv pip compile --no-config --no-managed-python --no-python-downloads \
    --python /absolute/common-python/bin/python3.14 --universal \
    --generate-hashes --no-header -o /absolute/new-profile/requirements.lock \
    requirements.txt /absolute/new-profile/profile.in
```

Node reads component metadata without executing the application.
Keep the resolver output outside the checkout. Preserve the constraints in
`homeassistant/package_constraints.txt` and the hashes of the selected archives.

## Scope

A successful resolution does not verify a target installation.
The standalone macOS arm64 environment with Python 3.14.8 crashed during
module finalization after SIGTERM. The responsible module is unknown.
Keep normal shutdown in the [installed service check](home-assistant/README.md).
It verifies the Ports runtime, including native extensions and the recorder.
Bluetooth, firmware operations and physical devices require separate tests.
