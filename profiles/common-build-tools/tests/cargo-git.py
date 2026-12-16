#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Verify that nested Git members stay pinned during a registry refresh."""
from pathlib import Path
import runpy
import tempfile
import tomllib

configure = runpy.run_path(Path(__file__).resolve().parents[1] / 'cargo-git.py')['configure']
revision = 'a' * 40
url = 'https://github.com/example/components'
with tempfile.TemporaryDirectory() as directory:
    work = Path(directory).resolve()
    root = work / ('components-' + revision)
    member = root / 'crates' / 'app' / 'reader'
    member.mkdir(parents=True)
    (root / 'Cargo.toml').write_text('[workspace]\nmembers = ["crates/app/reader"]\n')
    manifest = member / 'Cargo.toml'
    manifest.write_text('[package]\nname = "reader"\nversion = "1.0.0"\n')
    lock = work / 'Cargo.lock'
    lock.write_text(f'''version = 4
[[package]]
name = "reader"
version = "1.0.0"
source = "git+{url}?rev={revision}#{revision}"
[[package]]
name = "helper"
version = "2.0.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
[[package]]
name = "app"
version = "3.0.0"
''')
    config = work / 'vendor.toml'
    registry = work / 'registry'
    for _ in range(2):
        configure(lock, work, config, registry)
        assert registry.read_text().splitlines() == ['helper@2.0.0']
        assert tomllib.loads(manifest.read_text())['package']['workspace'] == str(root)
        tables = tomllib.loads(config.read_text())['source']
        assert tables[f'git+{url}?rev={revision}']['rev'] == revision
        assert (Path(tables[root.name]['directory']) / 'reader-1.0.0').resolve() == member
    lock.write_text(lock.read_text().replace('?rev=', '?branch='))
    try:
        configure(lock, work, config, registry)
    except ValueError as error:
        assert 'pinned Git source' in str(error)
    else:
        raise AssertionError('The registry refresh accepted a moving Git reference.')
print('PASS: nested Git members, registry package selection and pinned revisions')
