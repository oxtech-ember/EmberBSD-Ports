// SPDX-License-Identifier: BSD-2-Clause
// EmberBSD Ports, prepared with AI assistance.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { basename, dirname, join } from 'node:path';

const [phase, source, leaflet, distinfo, cache, tar] = process.argv.slice(2);
assert.ok(phase === 'fetch' || phase === 'build');
const checksums = (await readFile(distinfo, 'utf8')).split('\n');
const digest = (data, alg) => createHash(alg).update(data);

async function verify(file) {
  const data = await readFile(file);
  const name = basename(dirname(file)) + '/' + basename(file);
  assert.ok(checksums.includes('SHA256 (' + name + ') = ' +
    digest(data, 'sha256').digest('hex')), 'Bad source digest for ' + name);
  return data;
}

// post-fetch runs before the pkgsrc checksum phase.
await verify(source);
const archive = await verify(leaflet);
const name = 'Leaflet.MultiOptionsPolyline';
const spec = 'github:hgoebl/' + name;
const dep = 'file:' + basename(leaflet);
const root = basename(source, '.tar.gz');
const version = root.slice('betaflight-app-'.length);

async function install(dir) {
  // Always read the original manifests. A repeated build can reuse the work tree.
  const manifest = file => JSON.parse(execFileSync(tar,
    ['-xOf', source, root + '/' + file], { maxBuffer: 4 * 1024 * 1024 }));
  const pkg = manifest('package.json');
  const lock = manifest('package-lock.json');
  assert.equal(pkg.version, version);
  assert.equal(lock.packages[''].version, version);
  for (const item of [pkg, lock.packages['']]) {
    assert.equal(item.dependencies[name], spec);
    item.dependencies[name] = dep;
  }
  const entry = lock.packages['node_modules/' + name];
  assert.equal(entry.resolved,
    'git+ssh://git@github.com/hgoebl/Leaflet.MultiOptionsPolyline.git#ebd929f3f3c9f0eca9ef13d46ff04533aa1d3116');
  entry.resolved = dep;
  entry.integrity = 'sha512-' + digest(archive, 'sha512').digest('base64');
  for (const item of Object.values(lock.packages)) {
    if (!item.resolved || item === entry) continue;
    assert.ok(item.resolved.startsWith('https://registry.npmjs.org/'));
    assert.match(item.integrity, /^sha(512|384|256)-/);
  }
  await writeFile(join(dir, basename(leaflet)), archive);
  await writeFile(join(dir, 'package.json'), JSON.stringify(pkg, null, 2) + '\n');
  await writeFile(join(dir, 'package-lock.json'), JSON.stringify(lock, null, 2) + '\n');
  const npm = join(dirname(process.execPath), 'npm');
  execFileSync(process.execPath, [npm, 'ci', '--include=dev', '--include=optional', '--ignore-scripts', '--no-audit',
    '--no-fund', '--no-update-notifier', '--userconfig=/dev/null', '--cache', cache,
    phase === 'fetch' ? '--prefer-offline' : '--offline'], { cwd: dir, stdio: 'inherit' });
}

if (phase === 'fetch') {
  const tmp = await mkdtemp(join(dirname(source), '.betaflight-'));
  try {
    await install(tmp);
  } finally {
    await rm(tmp, { recursive: true, force: true });
  }
} else {
  await install(process.cwd());
}
