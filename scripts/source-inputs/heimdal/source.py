#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""Prepare and verify the pinned common pkgsrc heimdal source."""
import argparse
import hashlib
import importlib.util
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
PORTS = Path(__file__).resolve().parents[3]
PACKAGE = 'security/heimdal'
sys.path.insert(0, str(PORTS / 'pkgsrc/lang/llvm/files'))
import sdk_source
sys.path.append(str(PORTS / 'scripts'))
import prepared_receipt
import source_distdir
import source_export


def load_sdk(argv):
    sdk, argv = sdk_source.load_sdk(argv)
    globals()['SDK_SOURCE'] = sdk
    from emberbsd_sdk import jsonio, paths, process, sourceprep
    from emberbsd_sdk.errors import SDKError
    from emberbsd_sdk.publication import publish_directory_noreplace
    if getattr(sourceprep, 'PREPARED_TREE_API', None) != 1:
        raise SDKError('selected SDK lacks the prepared source tree API')
    globals().update(jsonio=jsonio, paths=paths, process=process, sourceprep=sourceprep,
                     SDKError=SDKError, publish_directory_noreplace=publish_directory_noreplace)
    return argv


def require(condition, message):
    if not condition:
        raise SDKError(message)


def read(path):
    handle, before = paths.open_regular(path)
    with handle:
        data = handle.read()
    paths.verify_stable(path, before)
    return data


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identity_module():
    module_path = PORTS / 'scripts/pkgsrc-source-identity.py'
    spec = importlib.util.spec_from_file_location('pkgsrc_source_identity', module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git_effective_identity(git):
    return identity_module().git_package_identity(PORTS, PACKAGE, git)


def source_identity(git):
    module = identity_module()
    return {'export': module.identity(PORTS, PACKAGE, git, SDK_SOURCE),
            'owner_sha256': digest(read(Path(__file__).resolve()))}


def recipe(exported):
    recipe_root = Path(exported) / PACKAGE
    common = read(recipe_root / 'dist.mk')
    matches = re.findall(rb'^DISTNAME=\s*(heimdal-[0-9]+\.[0-9]+\.[0-9]+)$', common, re.M)
    require(len(matches) == 1, 'ambiguous heimdal release')
    distname = matches[0].decode('ascii')
    archive = distname + '.tar.gz'
    info = read(recipe_root / 'distinfo').decode('utf-8')
    hashes = {}
    for label, key in (('SHA512', 'sha512'), ('BLAKE2s', 'blake2s'), ('Size', 'size')):
        values = re.findall(r'^' + label + r' \(' + re.escape(archive) + r'\) = (\S+)(?: bytes)?$', info, re.M)
        require(len(values) == 1, 'ambiguous heimdal archive ' + label)
        hashes[key] = int(values[0]) if key == 'size' else values[0]
    declared = re.findall(r'^SHA1 \((patch-[^)]+)\) = ([0-9a-f]{40})$', info, re.M)
    patches = sorted((recipe_root / 'patches').glob('patch-*'))
    require([p.name for p in patches] == sorted(name for name, _ in declared),
            'heimdal patch inventory differs from distinfo')
    for name, expected in declared:
        data = read(recipe_root / 'patches' / name)
        filtered = b''.join(line for line in data.splitlines(keepends=True) if b'$NetBSD' not in line)
        require(hashlib.sha1(filtered).hexdigest() == expected, 'heimdal patch checksum differs: ' + name)
    inputs = [recipe_root / 'Makefile', recipe_root / 'dist.mk', recipe_root / 'distinfo',
              recipe_root / 'files/heim_find_prime.h', *patches]
    identity = dict(distname=distname, archive=archive, **hashes,
                    recipe={str(path.relative_to(recipe_root)): digest(read(path)) for path in inputs})
    return identity, patches


def verify(source, git, archive=None, patch=None, pkgsrc_export=None, export_patch=None):
    # Check a caller's shared export before any early return: an unchanged
    # Git-identified receipt needs no export, but a broken one must not pass.
    shared = (identity_module().shared_export(pkgsrc_export, PORTS, git, SDK_SOURCE, export_patch or patch)
              if pkgsrc_export else None)
    identity = source_identity(git)
    record = jsonio.read_json(str(Path(source) / sourceprep.PREPARED_TREE_RECEIPT))
    old = record.get('identity') if isinstance(record, dict) else None
    record = sourceprep.validate_prepared_tree(source, package=PACKAGE, identity=old)
    prepared_receipt.require_current_identity(old, PACKAGE)
    if identity_module().current_git_package(old, identity['owner_sha256'], lambda: git_effective_identity(git)):
        # The receipt names the Git objects of the current effective recipe.
        require(identity == source_identity(git), 'pkgsrc export inputs changed during verification')
        return record
    require(patch and os.path.isabs(patch), 'effective heimdal verification requires an explicit patch')
    with tempfile.TemporaryDirectory(prefix='.heimdal-verify-') as tmp:
        selector = identity_module()
        exported = source_export.require_stage(shared, 'heimdal')
        require(identity == source_identity(git), 'pkgsrc export inputs changed during verification')
        require(archive and os.path.isabs(archive),
                'changed heimdal inputs require an explicit archive for payload comparison')
        prepared = prepare(archive, Path(tmp) / 'expected', patch, git, exported=exported)
        require(identity == source_identity(git), 'pkgsrc export inputs changed during verification')
        require(prepared['tree_sha256'] == record['tree_sha256'],
                'prepared heimdal differs from current effective source')
    return record


def refresh(source, git, archive, patch, pkgsrc_export=None, export_patch=None):
    return prepared_receipt.refresh(
        source, identity=lambda: (source_identity(git), git_effective_identity(git)),
        verify=lambda: verify(source, git, archive, patch, pkgsrc_export=pkgsrc_export, export_patch=export_patch))


def stabilize_wind_generator(root):
    """Remove wall-clock output from this OS source preparation only."""
    path = root / 'lib/wind/generate.py'
    data = read(path)
    before = (b"self.file.write('/* Automatically generated at ' +\n"
              b"                        datetime.datetime.now().isoformat() +\n"
              b"                        ' */\\n\\n')")
    after = b"self.file.write('/* Automatically generated by EmberBSD. */\\n\\n')"
    require(data.count(before) == 1, f'unexpected generated timestamp code in {path}')
    path.write_bytes(data.replace(before, after, 1))


def generate_os_sources(root):
    """Use the release's prototype lists and Unicode data for the BSD makefiles."""
    stabilize_wind_generator(root)
    perl = Path(sys.executable).resolve().with_name('perl')
    require(perl.is_file(), 'Heimdal source preparation requires Perl next to SDK Python')
    env = {'PATH': str(perl.parent), 'LC_ALL': 'C', 'PYTHONHASHSEED': '0'}

    def run(directory, command):
        done = subprocess.run(command, cwd=root / directory, env=env, stdout=sys.stderr)
        require(done.returncode == 0, f'Heimdal generator failed in {directory}')

    # Reuse the literal source lists in the pinned Automake inputs. Never
    # execute the makefile, its shell commands or target binaries here.
    for directory in ('kcm', 'kdc', 'lib/asn1', 'lib/gssapi', 'lib/hdb',
                      'lib/hx509', 'lib/kadm5', 'lib/krb5', 'lib/ntlm'):
        text = (root / directory / 'Makefile.am').read_text().replace('\\\n', ' ')
        values = dict(re.findall(r'^(\w+)[ \t]*=[ \t]*(.*)$', text, re.M))
        values['srcdir'] = '.'
        commands = re.findall(r'perl [./]+cf/make-proto\.pl (.*?)\s+\|\|', text)
        require(commands, f'missing Heimdal prototype rule in {directory}')
        for command in commands:
            for _ in range(2):
                command = re.sub(r'\$\((\w+)\)', lambda m: values.get(m[1], m[0]), command)
            require('$(' not in command, f'unknown prototype source in {directory}')
            args = shlex.split(command)
            output = args[args.index('-o' if '-o' in args else '-p') + 1]
            # Some GSS source lists include the header being generated.
            args = [word for word in args if word != './' + output]
            run(directory, [perl, root / 'cf/make-proto.pl', *args])
            require((root / directory / output).is_file(), f'missing generated {output}')

    for name, inputs in (
            ('bidi', ['rfc3454.txt']), ('map', ['rfc3454.txt']),
            ('errorlist', ['rfc3454.txt']), ('combining', ['UnicodeData.txt']),
            ('normalize', ['UnicodeData.txt', 'CompositionExclusions-3.2.0.txt']),
            ('punycode-examples', ['rfc3492.txt'])):
        run('lib/wind', [sys.executable, '-BS', 'gen-' + name + '.py', *inputs, '.'])


def prepare(archive, output, patch, git, exported=None):
    require(os.path.isabs(git) and os.path.isabs(patch), 'select absolute Git and patch executables')
    output = Path(output)
    require(output.is_absolute(), 'prepared source output must be absolute')
    output = Path(paths.canonical_existing(output.parent), output.name)
    require(not os.path.lexists(output), 'prepared source output already exists')
    paths.reject_overlap(str(output), str(PORTS))
    identity = source_identity(git)
    with tempfile.TemporaryDirectory(prefix='.heimdal-source-', dir=output.parent) as tmp:
        tmp = Path(tmp)
        exported = source_export.require_stage(exported, 'heimdal')
        metadata, patches = recipe(exported)
        archive = Path(paths.canonical_existing(source_distdir.select(archive, metadata['archive'])))
        require(archive.name == metadata['archive'], 'heimdal archive filename differs from recipe')
        data = read(archive)
        hashes = sourceprep.archive_hashes(data)
        require(all(hashes[key] == metadata[key] for key in ('sha512', 'blake2s', 'size')),
                'heimdal archive checksum differs from recipe')
        packed = tmp / archive.name
        packed.write_bytes(data)
        top = 'heimdal-' + metadata['distname']
        sourceprep.extract_archive(packed, tmp, top, 'heimdal')
        root = tmp / top
        # Match the recipe's post-extract copy before applying its patchset.
        source_header = Path(exported) / PACKAGE / 'files/heim_find_prime.h'
        header_data = read(source_header)
        require(digest(header_data) == metadata['recipe']['files/heim_find_prime.h'],
                'heimdal recipe header changed')
        (root / 'lib/hcrypto/heim_find_prime.h').write_bytes(header_data)
        for index, path in enumerate(patches):
            delta = read(path)
            require(digest(delta) == metadata['recipe']['patches/' + path.name], 'heimdal patch changed')
            sourceprep.apply_patch(patch, path, delta, root, 'heimdal',
                patch_args=('-p0', '-f', '-N', '-F0', '-V', 'none'),
                backup_directory=tmp / ('patch-backups-' + str(index)))
        require(not any(p.name.endswith(('.orig', '.rej')) for p in root.rglob('*')),
                'heimdal patch left a backup or reject')
        generate_os_sources(root)
        require(identity == source_identity(git), 'pkgsrc export inputs changed during preparation')
        identity = {'effective': git_effective_identity(git),
                    'owner_sha256': identity['owner_sha256']}
        record = prepared_receipt.write(root, package=PACKAGE, identity=identity)
        require(sourceprep.archive_hashes(read(archive)) == hashes, 'heimdal archive changed during preparation')
        publish_directory_noreplace(root, output)
    return record


def shared_tree(selected):
    """Return the run's shared pkgsrc export, bound to current inputs, if any."""
    if not selected.pkgsrc_export:
        return None
    require(selected.patch and os.path.isabs(selected.patch), 'select an absolute patch executable')
    return identity_module().shared_export(selected.pkgsrc_export, PORTS, selected.git, SDK_SOURCE, getattr(selected, 'export_patch', None) or selected.patch)


def main():
    sdk_source.install_signal_handlers()
    args = load_sdk(sys.argv[1:])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--git', required=True, help='absolute Git inspector')
    sub = parser.add_subparsers(dest='action', required=True)
    produce = sub.add_parser('prepare')
    archives = produce.add_mutually_exclusive_group(required=True)
    archives.add_argument('--archive')
    archives.add_argument('--distdir', type=source_distdir.Distdir,
                          help='directory with the distfile of the recipe')
    produce.add_argument('--output', required=True)
    produce.add_argument('--patch', required=True)
    produce.add_argument('--pkgsrc-export', help='export stage from scripts/pkgsrc-export-stage.py')
    produce.add_argument('--export-patch', help='patch used to create the shared export')
    check = sub.add_parser('verify-source')
    check.add_argument('--source', required=True)
    check.add_argument('--archive')
    check.add_argument('--patch')
    check.add_argument('--pkgsrc-export', help='export stage from scripts/pkgsrc-export-stage.py')
    check.add_argument('--export-patch', help='patch used to create the shared export')
    refresh_parser = sub.add_parser('refresh-source')
    refresh_parser.add_argument('--source', required=True)
    refresh_parser.add_argument('--archive', required=True)
    refresh_parser.add_argument('--patch', required=True)
    refresh_parser.add_argument('--pkgsrc-export', help='export stage from scripts/pkgsrc-export-stage.py')
    refresh_parser.add_argument('--export-patch', help='patch used to create the shared export')
    selected = parser.parse_args(args)
    try:
        if selected.action == 'prepare':
            record = prepare(selected.archive or selected.distdir, selected.output, selected.patch, selected.git,
                             exported=shared_tree(selected))
        elif selected.action == 'refresh-source':
            record = refresh(selected.source, selected.git, selected.archive, selected.patch, pkgsrc_export=selected.pkgsrc_export, export_patch=getattr(selected, 'export_patch', None))
        else:
            record = verify(selected.source, selected.git, selected.archive, selected.patch, pkgsrc_export=selected.pkgsrc_export, export_patch=getattr(selected, 'export_patch', None))
        sys.stdout.buffer.write(jsonio.json_bytes(record))
    except (SDKError, OSError, ValueError) as exc:
        sdk_source.exit_error(exc, 'heimdal source: ')


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        sdk_source.exit_error(error, 'heimdal source: ')
