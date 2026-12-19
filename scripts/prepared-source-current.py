#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""Refuse prepared sources made from a recipe other than this Ports checkout's.

A prepared tree carries the receipt its owner wrote when it prepared the tree.
The receipt names the effective pkgsrc recipe (after all Ports overlays) and
the owner script.  This check recomputes both for the current checkout from
Git object ids and small recipe files only: it neither exports pkgsrc nor
reads or hashes the prepared tree, so it costs seconds for every source.

A tree prepared from a different recipe or by a different owner script is
stale: prepare it again through its owner.
"""

import argparse
import contextlib
import copy
import functools
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
PORTS = Path(__file__).resolve().parents[1]
EXPORTER_SCRIPT = PORTS / 'scripts/prepare-pkgsrc.py'
RECEIPT = 'emberbsd-prepared-source.json'

# SDK source name -> (owner script, package).
OWNERS = {
    'zlib': ('scripts/source-inputs/zlib/source.py', 'devel/zlib'),
    'libarchive': ('scripts/source-inputs/libarchive/source.py', 'archivers/libarchive'),
    'libevent': ('scripts/source-inputs/libevent/source.py', 'devel/libevent'),
    'openssl': ('scripts/source-inputs/openssl/source.py', 'security/openssl'),
    'libfido2': ('scripts/source-inputs/libfido2/source.py', 'security/libfido2'),
    'libfetch': ('scripts/source-inputs/libfetch/source.py', 'net/libfetch'),
    'openldap': ('scripts/source-inputs/openldap/source.py', 'databases/openldap'),
    'unbound': ('scripts/source-inputs/unbound/source.py', 'net/unbound'),
    'openssh': ('scripts/source-inputs/openssh/source.py', 'security/openssh'),
    'heimdal': ('scripts/source-inputs/heimdal/source.py', 'security/heimdal'),
    'wpa': ('scripts/source-inputs/wpa/source.py', 'net/wpa_supplicant'),
    'mdns': ('scripts/source-inputs/mdns/source.py', 'net/mDNSResponder'),
    'dhcpcd': ('scripts/source-inputs/dhcpcd/source.py', 'net/dhcpcd'),
    'libcbor': ('scripts/source-inputs/libcbor/source.py', 'devel/libcbor'),
    'expat': ('scripts/source-inputs/expat/source.py', 'textproc/expat'),
    'byacc': ('scripts/source-inputs/byacc/source.py', 'devel/byacc'),
    'texinfo': ('scripts/source-inputs/texinfo/source.py', 'devel/gtexinfo'),
    'rcs': ('scripts/source-inputs/rcs/source.py', 'devel/rcs'),
    'diffutils': ('scripts/source-inputs/diffutils/source.py', 'devel/diffutils'),
    'grep': ('scripts/source-inputs/grep/source.py', 'textproc/grep'),
    'ekermit': ('scripts/source-inputs/ekermit/source.py', 'comms/ekermit'),
    'nvi': ('scripts/source-inputs/nvi/source.py', 'editors/nvi'),
    'top': ('scripts/source-inputs/top/source.py', 'sysutils/top'),
    'iscsi': ('scripts/source-inputs/iscsi/source.py', 'devel/netbsd-iscsi-lib'),
    'ntp': ('scripts/source-inputs/ntp/source.py', 'net/ntp4'),
    'libopts': ('scripts/source-inputs/autogen/source.py', 'devel/autogen'),
    'libpcap': ('scripts/source-inputs/libpcap/source.py', 'net/libpcap'),
    'tcpdump': ('scripts/source-inputs/tcpdump/source.py', 'net/tcpdump'),
    'tcp-wrappers': ('scripts/source-inputs/tcp_wrappers/source.py', 'security/tcp_wrappers'),
    'gettext': ('scripts/source-inputs/gettext/source.py', 'devel/gettext'),
    'tree-sitter': ('scripts/source-inputs/tree-sitter/source.py', 'textproc/tree-sitter'),
    'libxml2': ('scripts/source-inputs/libxml2/source.py', 'textproc/libxml2'),
    'ppp': ('scripts/source-inputs/ppp/source.py', 'net/pppd'),
    'tdb': ('scripts/source-inputs/tdb/source.py', 'databases/tdb'),
    'x11': ('scripts/source-inputs/xsrc/source.py', 'netbsd/xsrc'),
}


class Stale(Exception):
    pass


def load(path, name):
    # An owner script imports the helper modules next to it. Remove the
    # directory again, so the next owner does not find these helpers.
    directory = str(Path(path).parent)
    sys.path.append(directory)
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(directory)
    return module


@functools.cache
def selector():
    """One effective-package selector for every source of this process.

    Reading the export configuration walks every Ports overlay, so it is read
    once here instead of once per package."""
    module = load(PORTS / 'scripts/pkgsrc-source-identity.py', 'pkgsrc_source_identity')
    module._exporter = functools.cache(module._exporter)
    exporter = module._exporter(EXPORTER_SCRIPT)
    configuration = functools.cache(exporter.configuration)
    exporter.configuration = lambda root, **kwargs: configuration(Path(root).resolve(strict=True), **kwargs)
    families = functools.cache(exporter.version_families)
    exporter.version_families = lambda root: families(Path(root).resolve(strict=True))
    return module


def owner_module(name, path):
    """An owner script, sharing this process's selector."""
    module = load(path, 'owner_' + re.sub(r'\W', '_', name))
    if hasattr(module, 'identity_module'):
        module.identity_module = selector
    owner = getattr(module, 'Owner', None)
    if isinstance(owner, type) and owner.__module__ == module.__name__ and hasattr(owner, 'identity_module'):
        # A class-based producer creates an instance for each query.
        owner.identity_module = staticmethod(selector)
    return module


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def blob_id(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def recipe_files(selector, package, git, patch):
    """The effective recipe files of one package, rebuilt from their sources.

    Every file before infrastructure patches is checked against the Git blob
    id that the effective package identity names, so the bytes are exactly
    those that identity describes.  Infrastructure patches which name only
    recipe files of this package (not its distinfo, patches or exported
    files) are then applied as the export applies them."""
    inputs = selector.git_package_inputs(PORTS, package, git)
    exporter = selector._exporter(EXPORTER_SCRIPT)
    recipes, patches, files, _ = exporter.configuration(PORTS)
    overlay = dict(recipes).get(package)
    env = selector._git_environment()
    if overlay is not None:
        base = {relative: Path(overlay, relative).resolve(strict=True).read_bytes()
                for relative in inputs['tree'] if Path(overlay, relative).is_file()}
    else:
        upstream = PORTS / 'upstream/pkgsrc'
        base = {relative: subprocess.run([str(git), '-C', str(upstream), 'cat-file', 'blob', oid],
                                         stdout=subprocess.PIPE, check=True, env=env).stdout
                for relative, (_, oid) in
                selector._tree_rows(git, upstream, inputs['upstream'], package).items()}
    contents = dict(base)
    appended, replaced = [], set()
    for method, source, recipe, name in patches:
        if method == 'recipe-patch' and recipe == package:
            contents['patches/' + name] = Path(source).read_bytes()
            appended.append(f'SHA1 ({name}) = {exporter.patch_sha1(source)}\n')
            replaced.update(('patches/' + name, 'distinfo'))
    if appended:
        contents['distinfo'] += ''.join(appended).encode('utf-8')
    for source, destination in files:
        if destination.startswith(package + '/') and destination[len(package) + 1:] in inputs['tree']:
            contents[destination[len(package) + 1:]] = Path(source).read_bytes()
            replaced.add(destination[len(package) + 1:])
    for relative, (_, oid) in inputs['tree'].items():
        if relative not in contents or blob_id(contents[relative]) != oid:
            raise ValueError('cannot rebuild effective recipe file ' + package + '/' + relative)
    infrastructure = []
    for _, relative, _ in inputs['infrastructure_patches']:
        source = Path(PORTS, relative)
        targets = selector._patch_targets(source)
        # Git identity conservatively hashes opaque patches for every package.
        # Materialization applies only patches that touch this recipe.
        if targets is not None and not any(target.startswith(package + '/') for target in targets):
            continue
        if (targets is None or source.read_bytes().startswith(b'diff --git') or
                any(not target.startswith(package + '/') or
                    target[len(package) + 1:] in replaced or
                    target[len(package) + 1:].startswith('patches/') or
                    target[len(package) + 1:] == 'distinfo' for target in targets)):
            raise Stale(source.name + ' changes more than its recipe files; verify it through its owner')
        infrastructure.append(source)
    if infrastructure:
        if not patch or not os.path.isabs(patch):
            raise Stale('its recipe has infrastructure patches; select --patch')
        with tempfile.TemporaryDirectory(prefix='.recipe-current-') as temporary:
            root = Path(temporary)
            for relative, data in contents.items():
                target = root / package / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            for source in infrastructure:
                subprocess.run([patch, '-f', '-E', '-d', str(root), '-p1', '-F', '0', '-V', 'none',
                                '--no-backup-if-mismatch'], input=source.read_bytes(),
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            contents = {relative: (root / package / relative).read_bytes()
                        for relative in contents if (root / package / relative).is_file()}
    return contents


def current(name, identity, git, sdk, patch=None):
    """Raise Stale unless `identity` names the current recipe; return notes.

    The owner script a receipt names is provenance: a different owner digest
    is reported, not refused, because an owner change need not change the
    tree it prepares."""
    script, package = OWNERS[name]
    owner_path = PORTS / script
    owner_sha256 = (owner_module(name, owner_path).owner_digest() if name in ('openldap', 'libpcap', 'mdns', 'dhcpcd', 'zlib', 'tree-sitter')
                    else sha256(owner_path.read_bytes()))
    selector_module = selector()
    if isinstance(identity, dict) and set(identity) == {'effective', 'owner_sha256'}:
        if name == 'libarchive':
            now = selector_module.git_package_identity(PORTS, package, git)
        else:
            now = owner_module(name, owner_path).git_effective_identity(git)
        if not selector_module.matches_current_git_package(identity['effective'], now):
            raise Stale('it was prepared from another ' + package + ' recipe')
        return [] if identity['owner_sha256'] == owner_sha256 else ['prepared by another ' + script]
    if name == 'x11':
        owner = owner_module(name, owner_path)
        owner.load_sdk(['--sdk-source', sdk])
        now = owner.source_identity()
        if {k: v for k, v in identity.items() if k != 'owner_sha256'} != {k: v for k, v in now.items() if k != 'owner_sha256'}:
            raise Stale('it was prepared from another xsrc archive or patch set')
        return [] if identity.get('owner_sha256') == now['owner_sha256'] else ['prepared by another ' + script]
    if name == 'libopts' and isinstance(identity, dict) and {'recipe', 'generation_recipe'} <= set(identity):
        contents = recipe_files(selector_module, package, git, patch)
        recipe = {package + '/distinfo': sha256(contents['distinfo'])}
        for relative in sorted(contents):
            if re.fullmatch(r'patches/patch-[^/]+', relative):
                recipe[package + '/' + relative] = sha256(contents[relative])
        generation = load(owner_path.with_name('recipe.py'), 'autogen_recipe').generation_recipe
        with tempfile.TemporaryDirectory(prefix='.libopts-recipe-') as temporary:
            for relative in ('Makefile', 'Makefile.common', 'options.mk'):
                if relative in contents:
                    Path(temporary, relative).write_bytes(contents[relative])
            generated = generation(temporary)
        if identity['recipe'] != recipe or identity['generation_recipe'] != generated:
            raise Stale('it was prepared from another ' + package + ' recipe')
        return []
    raise Stale('its receipt does not name its recipe; prepare it again')


def exported_input_identity(ports_root, destinations, git):
    """Identify selected canonical-export files and patches without keying unrelated inputs."""
    root = Path(ports_root).resolve(strict=True)
    identity = selector()
    destinations = tuple(destinations)
    if (not destinations or len(set(destinations)) != len(destinations) or
            any(not isinstance(name, str) or not name or name.startswith('/') or
                any(part in ('', '.', '..') for part in name.split('/')) for name in destinations)):
        raise ValueError('invalid exported input paths')
    if not os.path.isabs(str(git)) or not os.path.isfile(git) or not os.access(git, os.X_OK):
        raise ValueError('git must be an absolute executable')
    exporter = identity._exporter(root / 'scripts/prepare-pkgsrc.py')
    records = exporter.configuration_records(root)
    upstream = root / 'upstream/pkgsrc'
    overlays = {name: [] for name in destinations}
    for method, _, source, destination, _, _ in records:
        if method == 'file' and destination in overlays:
            source = Path(source)
            if not source.is_absolute():
                source = root / source
            relative = source.relative_to(root).as_posix()
            overlays[destination].append([relative, identity._file_mode(source),
                                          identity._hash_objects(git, root, [source])[0]])

    def run(directory, *args):
        return subprocess.run([str(git), '-C', str(directory), *args], stdout=subprocess.PIPE,
                              check=True, env=identity._git_environment()).stdout.strip()

    pin = run(root, 'ls-files', '--stage', '--', 'upstream/pkgsrc').split()
    if len(pin) != 4 or pin[0] != b'160000' or pin[2] != b'0':
        raise ValueError('Expected one pinned pkgsrc gitlink')
    revision = pin[1].decode('ascii')
    if run(upstream, 'rev-parse', 'HEAD').decode('ascii') != revision:
        raise ValueError('pkgsrc checkout differs from its gitlink')
    tree = {}
    for name in destinations:
        if overlays[name]:
            tree[name] = None
            continue
        row = run(upstream, 'ls-tree', '-z', revision, '--', name)
        if not row:
            raise ValueError('missing exported upstream input: ' + name)
        metadata, _, path = row.partition(b'\t')
        mode, kind, oid = metadata.split()
        if path.rstrip(b'\0').decode('utf-8', 'surrogateescape') != name or kind != b'blob':
            raise ValueError('exported upstream input is not a file: ' + name)
        tree[name] = [mode.decode('ascii'), oid.decode('ascii')]

    patches = {name: [] for name in destinations}
    for method, _, source, _, _, manifest in records:
        source = Path(source)
        if not source.is_absolute():
            source = root / source
        manifest = Path(manifest) if manifest is not None else None
        if manifest is not None and not manifest.is_absolute():
            manifest = root / manifest
        relative = source.relative_to(root).as_posix()
        if method not in ('patch', 'git-apply'):
            continue
        data = source.read_bytes()
        sections = identity._update_patch_sections(data)
        if sections is None:
            targets = identity._patch_targets_bytes(data)
            affected = (name for name in destinations if not overlays[name] and
                        (targets is None or name in targets))
            for name in affected:
                item = [method, relative, 'opaque', identity._hash_objects(git, root, [source])[0]]
                if manifest is not None:
                    manifest_path = manifest.relative_to(root).as_posix()
                    item.append([manifest_path, identity._hash_objects(git, root, [manifest])[0]])
                patches[name].append(item)
            continue
        for name in destinations:
            if overlays[name]:
                continue
            selected = b''.join(section for targets, section in sections if name in targets)
            if selected:
                item = [method, relative, hashlib.sha256(selected).hexdigest()]
                if manifest is not None:
                    manifest_path = manifest.relative_to(root).as_posix()
                    item.append([manifest_path, identity._hash_objects(git, root, [manifest])[0]])
                patches[name].append(item)
    return {name: {'upstream': tree[name], 'files': overlays[name], 'patches': patches[name]}
            for name in destinations}


@contextlib.contextmanager
def describe_query_cache():
    """Reuse duplicate recipe queries for one describe batch only."""
    module = selector()
    names = ('git_package_inputs', '_plain_patch_sections', '_update_patch_sections')
    original = {name: getattr(module, name) for name in names}
    package_inputs = {}

    def cached_package_inputs(ports_root, package, git):
        key = Path(ports_root), package, git
        if key not in package_inputs:
            package_inputs[key] = original['git_package_inputs'](ports_root, package, git)
        # git_package_identity pops "upstream"; return an independent nested value.
        return copy.deepcopy(package_inputs[key])

    try:
        module.git_package_inputs = cached_package_inputs
        module._plain_patch_sections = functools.cache(original['_plain_patch_sections'])
        module._update_patch_sections = functools.cache(original['_update_patch_sections'])
        yield
    finally:
        for name, function in original.items():
            setattr(module, name, function)


def describe(item, git):
    """Return the current recipe of one source for a build plan.

    ITEM is a source name of OWNERS or a package path; a package path selects
    the owner script of that package, if there is one. The result has the
    package, the effective identity of the Git recipe (for most owners, the
    identity that a prepared receipt records) and the distfiles of the
    effective distinfo. Nothing is exported or prepared."""
    if '/' in item:
        package = item
        names = [name for name, (_, owned) in OWNERS.items() if owned == package]
        name = names[0] if names else None
    else:
        name, package = item, OWNERS[item][1]
    owner = owner_module(name, PORTS / OWNERS[name][0]) if name else None
    selector_module = selector()
    if owner is not None and hasattr(owner, 'git_effective_identity'):
        effective = owner.git_effective_identity(git)
    else:
        effective = selector_module.git_package_identity(PORTS, package, git)
    result = dict(package=package, effective=effective, distfiles=distfiles(selector_module, package, git))
    if package == 'cross/cross-libtool-base':
        result['exported_inputs'] = exported_input_identity(
            PORTS, ('EMBERBSD-CROSS-MK.CONF', 'EMBERBSD-DEFAULTS-MK.CONF', 'EMBERBSD-NATIVE-TOOLS.MK',
                    'mk/cwrappers.mk', 'mk/buildlink3/bsd.buildlink3.mk'), git)
    return result


_DISTFILE = re.compile(rb'^SHA512 \(([^)]+)\) = ')


def _names(lines, label):
    """The distfile names of distinfo LINES; a name with a directory is refused."""
    names = set()
    for line in lines:
        match = _DISTFILE.match(line)
        if match:
            name = match.group(1).decode('utf-8', 'surrogateescape')
            if '/' in name:
                raise ValueError(f'{label}: distfile {name} is in a DIST_SUBDIR; describe does not support it')
            names.add(name)
    return names


def distfiles(selector, package, git):
    """The distfiles that the effective distinfo of PACKAGE names.

    Only the distinfo is rebuilt: the overlay or upstream file, or the file
    that the export copies when the recipe has no distinfo, then the distinfo
    sections of the infrastructure patches. A patch can change other recipes
    too; only its section for this distinfo is read. The list can name a
    distfile that the recipe does not fetch; the producer selects its own."""
    inputs = selector.git_package_inputs(PORTS, package, git)
    exporter = selector._exporter(EXPORTER_SCRIPT)
    recipes, _, files, _ = exporter.configuration(PORTS)
    overlay = dict(recipes).get(package)
    target = package + '/distinfo'
    copied = [source for source, destination in files if destination == target]
    if copied:
        data = Path(copied[-1]).read_bytes()
    elif overlay is not None:
        path = Path(overlay, 'distinfo')
        data = path.read_bytes() if path.is_file() else b''
    else:
        # Read the upstream file. The identity row of the distinfo also
        # includes the lines of the recipe patches.
        upstream = PORTS / 'upstream/pkgsrc'
        row = selector._tree_rows(git, upstream, inputs['upstream'], package).get('distinfo')
        data = subprocess.run([str(git), '-C', str(upstream), 'cat-file', 'blob', row[1]],
                              stdout=subprocess.PIPE, check=True,
                              env=selector._git_environment()).stdout if row else b''
    names = _names(data.split(b'\n'), target)
    for _, relative, _ in inputs['infrastructure_patches']:
        patch = Path(PORTS, relative).read_bytes()
        if target.encode() not in patch:
            continue
        # This parser also reads Git patches with plain same-path sections.
        sections = selector._update_patch_sections(patch)
        if sections is None:
            raise ValueError(f'{relative}: cannot read its change of {target}')
        for targets, text in sections:
            if target not in targets:
                continue
            # The two header lines precede the hunks.
            lines = text.split(b'\n')[2:]
            names -= _names([line[1:] for line in lines if line.startswith(b'-')], relative)
            names |= _names([line[1:] for line in lines if line.startswith(b'+')], relative)
    return sorted(names)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk-source', required=True)
    parser.add_argument('--git', required=True, help='absolute Git inspector')
    parser.add_argument('--patch', help='absolute patch tool, for recipes with infrastructure patches')
    parser.add_argument('--source', action='append', default=[], metavar='NAME=PATH')
    parser.add_argument('--describe', action='append', default=[], metavar='NAME',
                        help='print the current recipe and distfiles of a source for a build plan')
    args = parser.parse_args()
    if args.describe:
        if args.source:
            parser.error('select --describe or --source')
        if any('/' not in item and item not in OWNERS for item in args.describe):
            parser.error('use --describe with a known source name or a package path')
        if not os.path.isabs(args.git):
            parser.error('select an absolute Git')
        with describe_query_cache():
            described = {item: describe(item, args.git) for item in args.describe}
        sys.stdout.write(json.dumps(described, sort_keys=True) + '\n')
        return 0
    if not os.path.isabs(args.git) or not os.path.isabs(args.sdk_source):
        parser.error('select an absolute Git and SDK source')
    stale, notes = [], []
    for item in args.source:
        name, sep, path = item.partition('=')
        if not sep or name not in OWNERS or not os.path.isabs(path):
            parser.error('use --source NAME=ABSOLUTE-PATH with a known source name')
        with open(os.path.join(path, RECEIPT), 'rb') as handle:
            record = json.loads(handle.read())
        if not isinstance(record, dict) or record.get('package') != OWNERS[name][1]:
            stale.append(f'{name}: {path} is not a prepared {OWNERS[name][1]} source')
            continue
        try:
            notes += [f'{name}: {path}: {note}' for note in
                      current(name, record.get('identity'), args.git, args.sdk_source, args.patch)]
        except Stale as exc:
            stale.append(f'{name}: {path} is stale: {exc}')
    for note in notes:
        sys.stderr.write('note: ' + note + '\n')
    if stale:
        sys.stderr.write('prepared sources do not match this Ports checkout:\n' +
                         ''.join('  ' + line + '\n' for line in stale))
        return 1
    sys.stdout.write(json.dumps({'current': sorted(item.partition('=')[0] for item in args.source)}) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
