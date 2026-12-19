// SPDX-License-Identifier: BSD-2-Clause
// EmberBSD Ports build helper, developed with AI assistance.
import { mkdir, mkdtemp, rm, rename, copyFile, cp, writeFile, readdir, readFile, lstat } from 'node:fs/promises';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';
import assert from 'node:assert/strict';

const names = ['main.cjs', 'serial.cjs', 'app-paths.cjs'];
const args = process.argv.slice(2);
if (args.length !== 8 || args[0] !== '--asar-module' || args[2] !== '--source' ||
    args[4] !== '--files' || args[6] !== '--work') {
  throw new Error('usage: build-shell.mjs --asar-module /absolute/asar.js --source /absolute/source --files /absolute/files --work /absolute/work');
}
const [, modulePath, , input, , files, , workArg] = args;
for (const p of [modulePath, input, files, workArg]) {
  if (!p.startsWith('/')) throw new Error('all paths must be absolute');
}
const work = resolve(workArg), output = join(work, 'app.asar');
const asar = await import(pathToFileURL(modulePath).href);
await mkdir(work, { recursive: true });
const manifest = JSON.parse(await readFile(join(input, 'package.json')));
assert.equal(manifest.name, 'betaflight-app');
const dist = join(input, 'src/dist');
assert.ok((await readFile(join(dist, 'index.html'), 'utf8')).includes('<script'));
const receiver = join(dist, 'components/tabs/receiver-msp/receiver_msp.html');
assert.ok((await readFile(receiver, 'utf8')).includes('<script'));
const stage = await mkdtemp(join(work, '.asar-stage-'));
const app = join(stage, 'app'), verified = join(stage, 'verified');
const candidate = join(stage, 'app.asar');
try {
  await mkdir(app);
  await mkdir(verified);
  await cp(dist, join(app, 'dist'), { recursive: true });
  await writeFile(join(app, 'package.json'), JSON.stringify({
    name: 'betaflight-configurator', productName: 'Betaflight Configurator',
    version: manifest.version, main: 'main.cjs', private: true
  }) + '\n');
  for (const name of names) await copyFile(join(files, name), join(app, name));
  await asar.createPackage(app, candidate);
  asar.extractAll(candidate, verified);
  async function compare(a, b, relative = '') {
    const left = (await readdir(a)).sort();
    const right = (await readdir(b)).sort();
    assert.deepEqual(right, left, `entry mismatch: ${relative}`);
    for (const n of left) {
      const x = join(a,n), y = join(b,n), rel = join(relative,n);
      const xs = await lstat(x), ys = await lstat(y);
      assert.equal(xs.isDirectory(), ys.isDirectory(), `type mismatch: ${rel}`);
      assert.equal(xs.isFile(), ys.isFile(), `type mismatch: ${rel}`);
      if (xs.isDirectory()) await compare(x,y,rel);
      else { assert(xs.isFile(), `unsupported entry: ${rel}`); assert.deepEqual(await readFile(y),await readFile(x), `content mismatch: ${rel}`); }
    }
  }
  await compare(app, verified);
  for (const name of names) assert.deepEqual(await readFile(join(verified,name)), await readFile(join(files,name)), `shell mismatch: ${name}`);
  await rename(candidate, output);
  console.log(output);
} finally {
  await rm(stage, { recursive: true, force: true });
}
