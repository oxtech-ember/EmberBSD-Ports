#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Index pinned desktop sources and select the archives for each Cargo.lock."""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import re
import sys
import tarfile
import tomllib


# A release can use several revisions of one workspace. Patch only the
# revision that provides each crate. Keep the patch itself in one file.
CRAFT_PATCHES = {
    'craft-automation': 'automation-hmac',
    'craft-docx': 'docx',
    'craft-font-catalog': 'font-catalog-harfrust',
    'craft-metadata': 'metadata',
    'craft-svg': 'svg',
    'craft-ui-contract': 'icon-svg',
    'craft-update': 'update-sha2',
    'craft-xml': 'craft-xml-042',
}


def git_revisions(lock):
    packages = lock['package'] + lock.get('patch', {}).get('unused', [])
    return {entry['source'] for entry in packages if entry.get('source', '').startswith('git+')}


def index(distdir, releases, locks, suffix='.tar.gz'):
    users = defaultdict(set)
    sources = {}
    checksums = {}
    settings = defaultdict(set)
    for distname in sorted(releases):
        app = distname.rsplit('-', 1)[0]
        archive = distname + suffix
        with tarfile.open(distdir / archive, 'r|gz') as source:
            for entry in source:
                if entry.name == distname + '/Cargo.lock' and entry.isfile():
                    original = tomllib.load(source.extractfile(entry))
                    break
            else:
                raise ValueError(f'Missing root Cargo.lock in {archive}')
        lock = tomllib.loads((locks / app / 'Cargo.lock').read_text())
        if git_revisions(original) != git_revisions(lock):
            raise ValueError(f'Git inputs changed for {app}. Check the release and the lockfile.')
        checksums[archive] = None
        for pkg in lock['package'] + lock.get('patch', {}).get('unused', []):
            url = pkg.get('source')
            if not url:
                continue
            if url == 'registry+https://github.com/rust-lang/crates.io-index':
                name = pkg['name'] + '-' + pkg['version'] + '.crate'
                expected = pkg['checksum']
            else:
                match = re.fullmatch(r'git\+https://github\.com/([\w.-]+/[\w.-]+)\?rev=([0-9a-f]{40})#\2', url)
                if not match:
                    raise ValueError(f'Unsupported source in {app}: {url}')
                repo, revision = match.groups()
                repo = repo.removesuffix('.git')
                if repo == 'storytold/craft-libs' and 'x11rb' in pkg.get('dependencies', []):
                    component = pkg['name'].removeprefix('craft-')
                    if not re.fullmatch(r'[a-z0-9-]+', component):
                        raise ValueError(f'Invalid workspace component: {component}')
                    path = f'../craft-libs-{revision}/crates/{component}/Cargo.toml'
                    settings['DESKTOP_X11_MANIFESTS+=\t' + path].add(app)
                if repo == 'storytold/craft-libs' and pkg['name'] == 'craft-font-store':
                    settings[f'ARTCRAFT_FONT_STORE_SRC=\tcraft-libs-{revision}'].add(app)
                if repo == 'storytold/craft-libs' and pkg['name'] == 'craft-jxl':
                    settings[f'ARTCRAFT_JXL_MANIFESTS+=\t../craft-libs-{revision}/Cargo.toml'].add(app)
                if repo == 'storytold/craft-libs' and pkg['name'] in ('craft-dialogs', 'craft-platform'):
                    if any(dep.split()[0] == 'zbus' for dep in pkg.get('dependencies', [])):
                        component = pkg['name'].removeprefix('craft-')
                        settings[f'ARTCRAFT_GIT_PATCHES+=\tcraft-libs-{revision} {component}-zbus6'].add(app)
                if repo == 'storytold/craft-libs' and pkg['name'] in CRAFT_PATCHES:
                    patch = CRAFT_PATCHES[pkg['name']]
                    settings[f'ARTCRAFT_GIT_PATCHES+=\tcraft-libs-{revision} {patch}'].add(app)
                name = repo.split('/')[1] + '-' + revision + '.tar.gz'
                link = f'https://codeload.github.com/{repo}/tar.gz/{revision}'
                if sources.setdefault(name, link) != link:
                    raise ValueError('Conflicting Git source: ' + name)
                expected = None
            if checksums.setdefault(name, expected) != expected:
                raise ValueError('Conflicting Cargo checksum: ' + name)
            users[name].add(app)
    return checksums, users, sources, settings


def patch_inputs(root, releases):
    """Keep package patches in their own recipes and reject ambiguous checksums."""
    if len(releases) == 1:
        return sorted((root / 'patches').glob('patch-*'))
    pkgsrc = Path(__file__).resolve().parents[1] / 'pkgsrc'
    by_name = {}
    for release in releases:
        app = release.rsplit('-', 1)[0]
        if not re.fullmatch(r'[a-z0-9-]+', app):
            raise ValueError(f'Invalid application name: {app}')
        for patch in pkgsrc.glob(f'*/{app}/patches/patch-*'):
            if patch.name in by_name:
                raise ValueError(f'Duplicate shared patch name: {patch.name}')
            by_name[patch.name] = patch
    return [by_name[name] for name in sorted(by_name)]


def patch_checksums(patches):
    for patch in patches:
        data = b''.join(line for line in patch.read_bytes().splitlines(True) if b'$NetBSD' not in line)
        yield f'SHA1 ({patch.name}) = {hashlib.sha1(data).hexdigest()}'


def refresh_patches(recipe):
    """Replace only this recipe's patch entries. Leave the archives intact."""
    recipe = recipe.resolve(strict=True)
    path = (recipe / 'distinfo').resolve(strict=True)
    if path.name != 'artcraft.distinfo' and not (recipe / 'cargo-depends.mk').is_file():
        raise ValueError(f'No generated Cargo catalog for {recipe}')
    shared = path.name == 'artcraft.distinfo'
    prefix = f'patch-{recipe.name}_' if shared else 'patch-'
    patches = sorted((recipe / 'patches').glob('patch-*'))
    if any(not item.name.startswith(prefix) for item in patches):
        raise ValueError(f'Shared patch names must start with {prefix}')
    lines = path.read_text().splitlines()
    archives = [line for line in lines if not line.startswith('SHA1 (patch-')]
    if not any(line.startswith('BLAKE2s (') for line in archives):
        raise ValueError(f'Missing archive checksums in {path}')
    others = [line for line in lines if line.startswith('SHA1 (patch-')
              and not line.startswith('SHA1 (' + prefix)]
    updated = archives + sorted(others + list(patch_checksums(patches)))
    if updated != lines:
        path.write_text('\n'.join(updated) + '\n')


def archive_digests(stream, name, expected):
    """Read a bounded block once for all required archive digests."""
    blake = hashlib.blake2s()
    sha512 = hashlib.sha512()
    cargo = hashlib.sha256() if expected else None
    size = 0
    while block := stream.read(1024 * 1024):
        size += len(block)
        blake.update(block)
        sha512.update(block)
        if cargo is not None:
            cargo.update(block)
    if cargo is not None and cargo.hexdigest() != expected:
        raise ValueError('Cargo checksum mismatch: ' + name)
    return (f'BLAKE2s ({name}) = {blake.hexdigest()}',
            f'SHA512 ({name}) = {sha512.hexdigest()}',
            f'Size ({name}) = {size} bytes')


def archive_rows(distdir, checksums):
    """Use the SDK job budget and emit results in archive name order."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pkgsrc/lang/llvm/files'))
    import sdk_source
    sdk_source.load_sdk([])
    from emberbsd_sdk.cpu_capacity import resolve_jobs
    from emberbsd_sdk.paths import open_regular, verify_stable

    def inspect(name):
        path = distdir / name
        stream, before = open_regular(path)
        with stream:
            rows = archive_digests(stream, name, checksums[name])
        verify_stable(path, before)
        return rows

    jobs = resolve_jobs(os.environ.get('CROSS_JOBS'), option='CROSS_JOBS')
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for rows in pool.map(inspect, sorted(checksums)):
            yield from rows


def write_catalog(root, distdir, releases, locks, suffix='.tar.gz'):
    checksums, users, sources, settings = index(distdir, releases, locks, suffix)
    groups = defaultdict(list)
    for name in sorted(users):
        groups[tuple(sorted(users[name]))].append(name)
    for setting in sorted(settings):
        groups[tuple(sorted(settings[setting]))].append(setting)
    lines = ['# $NetBSD$', '# Generated by scripts/artcraft-inputs.py from resolved Cargo.lock files.', '']
    for group in sorted(groups, key=lambda group: (-len(group), group)):
        conditional = len(group) < len(releases)
        if conditional:
            lines.append('.if ' + ' || '.join('${ARTCRAFT_NAME} == "' + app + '"' for app in group))
        for name in groups[group]:
            if name in settings:
                lines.append(name)
            elif name in sources:
                lines += ['DISTFILES+=\t' + name, f'SITES.{name}=\t-{sources[name]}']
            else:
                lines.append('CARGO_CRATE_DEPENDS+=\t' + name.removesuffix('.crate'))
        if conditional:
            lines.append('.endif')
        lines.append('')
    info = ['$NetBSD$', '', *archive_rows(distdir, checksums)]
    shared = len(releases) > 1
    info.extend(patch_checksums(patch_inputs(root, releases)))
    (root / ('artcraft-lock.mk' if shared else 'cargo-depends.mk')).write_text('\n'.join(lines))
    (root / ('artcraft.distinfo' if shared else 'distinfo')).write_text('\n'.join(info) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--distdir', type=Path)
    parser.add_argument('--locks', type=Path, help='Directory with NAME/Cargo.lock for each application')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--patches-only', action='store_true',
                        help='Update only the patches of the recipe in --output')
    parser.add_argument('--suffix', choices=('.tar.gz', '.crate'), default='.tar.gz')
    parser.add_argument('releases', nargs='*', metavar='DISTNAME')
    args = parser.parse_args()
    if args.patches_only:
        if args.releases or args.locks or args.distdir:
            parser.error('--patches-only requires only the recipe directory in --output')
        refresh_patches(args.output)
    else:
        if not (args.distdir and args.locks and args.releases):
            parser.error('specify --distdir, --locks and at least one DISTNAME')
        write_catalog(args.output, args.distdir, args.releases, args.locks, args.suffix)
