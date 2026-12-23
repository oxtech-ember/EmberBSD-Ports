# SPDX-License-Identifier: BSD-2-Clause
"""Check that Git holds every patch that the recipe metadata declares.

The scope is the complete recipe layers: pkgsrc/ and
profiles/common-build-tools/recipes.  A distinfo file can be a symbolic link
to a file that several recipes share.  A patch that the shared file declares
must then be in one of those recipes.  Origin: EmberBSD (AI-assisted).
"""
import collections
import hashlib
import os
import re
import subprocess
import sys

SCOPE = ['pkgsrc', 'profiles/common-build-tools/recipes']
ENTRY = re.compile(r'^SHA1 \((patch-[A-Za-z0-9_.+-]+)\) = ([0-9a-f]{40})$')


def fail(message):
    print(message, file=sys.stderr)
    fail.count += 1


fail.count = 0


def git(root, *args):
    return subprocess.run(['git', '-C', root, *args], check=True,
                          capture_output=True).stdout.decode()


def patch_sum(data):
    # pkgsrc leaves the RCS identifier lines out of a patch sum.
    lines = data.splitlines(True)
    return hashlib.sha1(
        b''.join(x for x in lines if b'$NetBSD' not in x)).hexdigest()


def main():
    if len(sys.argv) != 2:
        sys.exit('Usage: check-published-patches.py PORTS_REPOSITORY')
    root = os.path.realpath(sys.argv[1])
    if os.path.realpath(git(root, 'rev-parse', '--show-toplevel').strip()) != root:
        print('The argument must be the Ports repository root.', file=sys.stderr)
        sys.exit(2)
    tracked = set(git(root, 'ls-files', '-z').split('\0'))
    scoped = git(root, 'ls-files', '-z', '--', *SCOPE).split('\0')
    recipes = [p for p in scoped if p.endswith('/distinfo')]
    if not recipes:
        sys.exit('No complete recipe source metadata is tracked.')

    directories = collections.defaultdict(list)  # metadata file -> recipes
    metadata = {}                                # recipe -> metadata file
    for path in recipes:
        full = os.path.join(root, path)
        if not os.path.isfile(full):
            sys.exit('Missing tracked source metadata: ' + path)
        target = os.path.relpath(os.path.realpath(full), root)
        if target not in tracked:
            fail('Shared source metadata is not tracked by Git: ' + target)
            continue
        metadata[os.path.dirname(path)] = target
        directories[target].append(os.path.dirname(path))

    declared = {}
    for target in directories:
        entries = {}
        with open(os.path.join(root, target), errors='replace') as f:
            for line in f:
                if not line.startswith('SHA1 (patch-'):
                    continue
                match = ENTRY.match(line.rstrip('\n'))
                if match is None:
                    print('Unsupported patch entry in ' + target,
                          file=sys.stderr)
                    sys.exit(2)
                entries[match.group(1)] = match.group(2)
        declared[target] = entries
        # The owner of a shared file can hold patches of its own.
        owners = set(directories[target])
        if os.path.basename(target) == 'distinfo':
            owners.add(os.path.dirname(target))
        for name in entries:
            places = [d + '/patches/' + name for d in sorted(owners)]
            found = [p for p in places if p in tracked]
            if not found:
                fail('Declared patch is not tracked by Git: ' + places[0])
            elif not any(os.path.isfile(os.path.join(root, p)) for p in found):
                fail('Missing declared patch: ' + found[0])

    patches = 0
    for path in scoped:
        directory, sep, name = path.rpartition('/patches/')
        if not sep or not name.startswith('patch-') or directory not in metadata:
            continue
        full = os.path.join(root, path)
        if not os.path.isfile(full):
            if os.path.islink(full):
                fail('Patch link has no target: ' + path)
            continue  # reported above if the metadata declares it
        want = declared[metadata[directory]].get(name)
        if want is None:
            fail('Patch is not declared in distinfo: ' + path)
            continue
        with open(full, 'rb') as f:
            if patch_sum(f.read()) != want:
                fail('Patch sum does not match distinfo: ' + path)
                continue
        patches += 1

    if fail.count:
        sys.exit(1)
    links = sum(1 for d, t in metadata.items() if t != d + '/distinfo')
    print('PASS: %d recipe distinfo files (%d shared links), %d patches: '
          'declared, tracked and with matching sums'
          % (len(metadata), links, patches))


main()
