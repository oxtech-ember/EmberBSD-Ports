#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD; AI-assisted dependency revision check.
"""Check dependency patterns against conditional package revisions.

Some Ports packages set PKGREVISION only for the NetBSD cross build or only
for the native host build. A dependency pattern that names such a package
with an nb revision must be satisfiable by the revision of the same build:

* an exact pattern (NAME-VERSION) on such a package is an error, because
  any later revision bump leaves it behind, and the pkgsrc depends step then
  rebuilds the provider in place inside the consumer's build;
* NAME>=VERSIONnbN (or >) needs a revision of at least N in each build the
  pattern applies to: cross for a pattern inside a cross-only block, native
  for one inside a native-only block or in TOOL_DEPENDS, both otherwise.
  A build for which the provider sets PKG_FAIL_REASON is not compared.

The check is static. It reads the Makefiles and .mk files of the tree,
follows the provider's own includes of other Makefiles in the tree, and
evaluates the defined(VAR) conditions that a wrapper package such as
textproc/icu-devel sets before it includes the shared Makefile. The
revision is compared when the pattern names the version that the static
PKGNAME or DISTNAME of the provider gives; any other pattern is left to
scripts/check-export-depends.py, which evaluates the real PKGNAME.

With --base REV it also rejects a bookkeeping revision bump: a PKGREVISION
that the change since REV (commits and the working tree) raises or adds is a
new package, so the same change must change what the package installs. A
bump is accepted when, in the directory of the file that sets it, another
statement or file changes (a patch, distinfo, PLIST, files/, options, a
dependency), when a patch in a shared literal PATCHDIR changes,
when an included recipe fragment changes its inputs, or
when the change raises BUILDLINK_ABI_DEPENDS in a
buildlink3.mk that the package includes directly or through literal
recipe includes. This covers a provider whose SONAME changed (see
scripts/compare-built-providers.py). Comments, blank lines, *.md, README
files and tests/ are not package changes.

One bump needs no recipe change: a rebuild on an older base system. Its line
must end with the exact marker "# base: EmberBSD N.N", for example
    PKGREVISION=	2 # base: EmberBSD 11.2
The marker covers only a revision that the same line raises or adds.
"""
import argparse
import functools
from itertools import zip_longest
import os
from pathlib import Path
import difflib
import re
import subprocess
import sys

DEP_RE = re.compile(r'^(BUILDLINK_(?:API|ABI)_DEPENDS\.[\w.+-]+?|DEPENDS|BUILD_DEPENDS|'
                    r'TOOL_DEPENDS|TEST_DEPENDS)\s*[+?:!]?=\s*(.*)$')
FAIL_RE = re.compile(r'^PKG_FAIL_REASON\s*\+=')
REV_RE = re.compile(r'^PKGREVISION\s*[?:!]?=\s*([^#]*?)\s*(?:#.*)?$')
SET_RE = re.compile(r'^([A-Za-z_][\w.]*)\s*[?:!]?=\s*(\S.*)?$')
INC_RE = re.compile(r'^\.\s*include\s+"([^"$]+)"')
COND_RE = re.compile(r'^\.\s*(if|ifdef|ifndef|elif|else|endif)\b(.*)$')
PATTERN_RE = re.compile(r'^([A-Za-z0-9_.+-]+?)(>=|>|-)([0-9][^:{}<>\[\]*?]*?)(?:nb(\d+))?$')
CROSS = 'USE_CROSS_COMPILE'
BASE_MARK_RE = re.compile(r'PKGREVISION=[ \t]*[0-9]+[ \t]+# base: EmberBSD [0-9]+\.[0-9]+')


@functools.lru_cache(maxsize=None)
def logical_lines(path):
    """Return (line number, text) pairs with backslash continuations joined."""
    try:
        raw = path.read_text(encoding='utf-8', errors='replace').split('\n')
    except OSError:
        return ()
    lines, buf, start = [], '', 0
    for number, line in enumerate(raw, 1):
        if not buf:
            start = number
        if line.endswith('\\'):
            buf += line[:-1] + ' '
            continue
        lines.append((start, (buf + line).strip()))
        buf = ''
    return tuple(lines)


def context(stack):
    """Return cross, native or any for a stack of (condition, negated)."""
    for cond, negated in stack:
        if CROSS not in cond:
            continue
        positive = re.search(CROSS + r'[^}]*}\s*==\s*"yes"', cond) is not None
        negative = re.search(CROSS + r'[^}]*}\s*!=\s*"yes"', cond) is not None
        if positive and not negative:
            return 'native' if negated else 'cross'
        if negative and not positive and not negated:
            return 'native'
    return 'any'


DEFINED_RE = re.compile(r'\s*!?\s*defined\(([\w.]+)\)\s*')
EXPR_RE = re.compile(r'\$\{([\w.]+)((?::[^:}]*)*)\}')


def expand(text, values, depth=0, *, symbolic=False):
    """Expand ${VAR} and ${VAR:S/old/new/} from static values, or None."""
    if text is None or depth > 8:
        return None
    def one(m):
        if symbolic and m.group(1) not in values and not m.group(2):
            return m.group(0)
        value = expand(values.get(m.group(1)), values, depth + 1, symbolic=symbolic)
        if value is None:
            raise KeyError(m.group(1))
        for mod in filter(None, m.group(2).split(':')):
            if len(mod) < 4 or mod[0] != 'S':
                raise KeyError(mod)
            delim = mod[1]
            parts = mod[2:].split(delim)
            if len(parts) < 2:
                raise KeyError(mod)
            old, new = parts[0], parts[1]
            anchor_start, anchor_end = old.startswith('^'), old.endswith('$')
            old = old.strip('^$')
            if anchor_start and value.startswith(old):
                value = new + value[len(old):]
            elif anchor_end and value.endswith(old):
                value = value[:len(value) - len(old)] + new
            elif not anchor_start and not anchor_end:
                value = value.replace(old, new, 1)
        return value
    try:
        result = EXPR_RE.sub(one, text)
    except KeyError:
        return None
    return result if symbolic or '$' not in result else None


def version_of(values):
    name = expand(values.get('PKGNAME') or values.get('DISTNAME'), values)
    if not name:
        return None
    m = re.match(r'^.+?-([0-9][^-]*)$', name)
    return m.group(1) if m else None


def defined_state(stack, defines):
    """False when a defined(VAR) condition of the stack is known false."""
    for cond, negated in stack:
        m = re.fullmatch(r'\s*!?\s*defined\(([\w.]+)\)\s*', cond)
        if not m:
            continue
        value = m.group(1) in defines
        if cond.strip().startswith('!'):
            value = not value
        if negated:
            value = not value
        if not value:
            return False
    return True


class Tree:
    def __init__(self, roots):
        self.roots = [Path(r) for r in roots]
        self.dirs = {}
        for root in self.roots:
            for category in sorted(root.iterdir()) if root.is_dir() else ():
                if not category.is_dir() or category.name.startswith('.'):
                    continue
                for package in sorted(category.iterdir()):
                    if (package / 'Makefile').is_file():
                        rel = package.relative_to(root).as_posix()
                        self.dirs.setdefault(rel, package)

    def resolve(self, rel):
        for root in self.roots:
            path = root / rel
            if path.is_file():
                return path
        return None

    def revisions(self, rel):
        """Return the PKGREVISION of the cross and of the native build.

        The 'version' key has the package version when the static values of
        PKGNAME or DISTNAME give it, and 'fails' the builds that set
        PKG_FAIL_REASON for the whole package.
        """
        found = []
        defines = set()
        values = {}
        seen = set()

        def walk(path, stack):
            if path in seen:
                return
            seen.add(path)
            for _, line in logical_lines(path):
                m = COND_RE.match(line)
                if m:
                    word, rest = m.group(1), m.group(2).strip()
                    if word in ('if', 'ifdef', 'ifndef'):
                        if word == 'ifdef':
                            rest = 'defined(%s)' % rest
                        elif word == 'ifndef':
                            rest = '!defined(%s)' % rest
                        stack.append((rest, False))
                    elif word == 'elif' and stack:
                        stack[-1] = ('', False)
                    elif word == 'else' and stack:
                        stack[-1] = (stack[-1][0], True)
                    elif word == 'endif' and stack:
                        stack.pop()
                    continue
                if not defined_state(stack, defines):
                    continue
                m = REV_RE.match(line)
                if m:
                    found.append((context(stack), m.group(1)))
                    continue
                if (FAIL_RE.match(line) and context(stack) != 'any' and
                        sum(1 for c, _ in stack if not DEFINED_RE.fullmatch(c)) == 1):
                    found.append((context(stack), None))
                    continue
                m = INC_RE.match(line)
                if m:
                    name = m.group(1)
                    if name.startswith('../../'):
                        target = None if name.startswith('../../mk/') else \
                            self.resolve(name[len('../../'):])
                    else:
                        target = path.parent / name
                    if target is not None and target.is_file() and not \
                            target.name.endswith(('buildlink3.mk', 'builtin.mk', 'options.mk')):
                        walk(target, list(stack))
                    continue
                m = SET_RE.match(line)
                if m and not stack:
                    defines.add(m.group(1))
                    if m.group(1) in ('DISTNAME', 'PKGNAME', 'PKGNAME_BASE') or \
                            m.group(1) not in values:
                        values[m.group(1)] = (m.group(2) or '').split('#')[0].strip()

        walk(self.dirs[rel] / 'Makefile', [])
        # A later assignment overrides an earlier one in the same build.
        result = {'version': version_of(values), 'fails': set(), 'conditional': False}
        if any(r is not None and not (expand(r, values) or '').isdigit() for _, r in found):
            # A computed revision is left to scripts/check-export-depends.py.
            result['version'] = None
        for build in ('cross', 'native'):
            result[build] = 0
        for ctx, revision in found:
            if revision is None:
                result['fails'].add(ctx)
                continue
            if ctx != 'any':
                result['conditional'] = True
            for build in (('cross', 'native') if ctx == 'any' else (ctx,)):
                result[build] = int(expand(revision, values) or 0)
        return result


def patterns(tree):
    """Yield (file, line, context, pattern, pkgpath hint) of every pattern."""
    for root in tree.roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames
                           if not d.startswith('.') and d not in ('work', 'CVS')]
            for name in sorted(filenames):
                if not (name == 'Makefile' or name.endswith('.mk') or
                        name.startswith('Makefile.')):
                    continue
                path = Path(dirpath) / name
                stack = []
                for number, line in logical_lines(path):
                    m = COND_RE.match(line)
                    if m:
                        word, rest = m.group(1), m.group(2).strip()
                        if word in ('if', 'ifdef', 'ifndef'):
                            stack.append((rest, False))
                        elif word == 'elif' and stack:
                            stack[-1] = (rest, False)
                        elif word == 'else' and stack:
                            stack[-1] = (stack[-1][0], True)
                        elif word == 'endif' and stack:
                            stack.pop()
                        continue
                    m = DEP_RE.match(line)
                    if not m:
                        continue
                    # pkgsrc builds a TOOL_DEPENDS provider for the build host.
                    kind = 'native' if m.group(1) == 'TOOL_DEPENDS' else context(stack)
                    for word in m.group(2).split('#')[0].split():
                        pattern, _, where = word.partition(':')
                        hint = where[len('../../'):] if where.startswith('../../') else None
                        yield path, number, kind, pattern, hint


def check(tree):
    by_name = {}
    for rel in tree.dirs:
        by_name.setdefault(rel.rsplit('/', 1)[1], []).append(rel)
    cache = {}
    findings = []
    for path, number, ctx, pattern, hint in patterns(tree):
        m = PATTERN_RE.match(pattern)
        if not m:
            continue
        name, op, version, nb = m.groups()
        rel = hint if hint in tree.dirs else None
        if rel is None:
            candidates = by_name.get(name, [])
            if len(candidates) != 1:
                continue
            rel = candidates[0]
        if rel not in cache:
            cache[rel] = tree.revisions(rel)
        revisions = cache[rel]
        fails = revisions['fails']
        conditional = revisions['conditional'] or bool(fails)
        where = '%s:%d' % (path, number)
        if op == '-' and conditional:
            findings.append('%s: exact pattern %s on %s, which sets a '
                            'conditional PKGREVISION; use >=' % (where, pattern, rel))
            continue
        if nb is None or revisions.get('version') != version:
            continue
        for build in (('cross', 'native') if ctx == 'any' else (ctx,)):
            if build in fails:
                continue
            have = revisions[build]
            if int(nb) > have:
                findings.append('%s: %s needs nb%s but the %s build of %s has '
                                'PKGREVISION %s' % (where, pattern, nb, build, rel, have))
    return findings


# Literal pkgsrc lower bounds, including exact-version patterns used by buildlink.
MAKE_ASSIGN = re.compile(r'^([A-Za-z_][\w.+-]*?)\s*(\+=|\?=|:=|!=|=)\s*(.*)$')
ABI_FLOOR = re.compile(r'((?:[\w.+-]|\$\{[A-Za-z_][\w.]*\})+?)(>=|>|-)([0-9][a-zA-Z0-9._+-]*)'
                       r'(?:<=?[0-9][a-zA-Z0-9._+-]*|\{,nb\*\}|nb\*)?')
DEWEY_PART = re.compile(r'nb[0-9]*|[0-9]+|alpha|beta|pre|rc|pl|[a-z._]')
DEWEY_MODIFIER = {'alpha': -3, 'beta': -2, 'pre': -1, 'rc': -1, '.': 0, '_': 0, 'pl': 0}


def _recipe_include(rel, include):
    """Resolve a literal include inside a package. Exclude the pkgsrc framework."""
    target = os.path.normpath(os.path.join(os.path.dirname(rel), include[1]))
    if target.startswith(('/', '../', 'mk/')) or target.count('/') < 2:
        return None
    return target


def _git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True).stdout


def _statements(text):
    """Logical lines without comments and blank lines."""
    return [line for _, line in _logical(text) if line]


def _base_marks(text):
    """One flag for each statement: its line raises a revision for an older base."""
    raw = text.split('\n')
    return [BASE_MARK_RE.fullmatch(raw[number - 1]) is not None for number, line in _logical(text) if line]


def _logical(text):
    lines, buf, start = [], '', 0
    for number, line in enumerate(text.split('\n'), 1):
        if not buf:
            start = number
        if line.endswith('\\'):
            buf += line[:-1] + ' '
            continue
        raw = buf + line
        statement = raw.strip()
        if statement.startswith('#'):
            statement = ''
        elif not raw.startswith('\t'):
            # Like bmake, skip escaped characters and the # in the :[#] modifier.
            for token in re.finditer(r'\\.|(?<!\[)(#)', raw):
                if token[1]:
                    statement = raw[:token.start()].strip()
                    break
        lines.append((start, statement))
        buf = ''
    return lines


def _abi_version(version):
    """Read Dewey components and the nb revision as in pkg_install's lib/dewey.c."""
    parts = []
    nb = 0
    for token in DEWEY_PART.findall(version.lower()):
        if token.startswith('nb'):
            nb = int(token[2:] or '0')
        elif token.isdigit():
            parts.append(int(token))
        elif token in DEWEY_MODIFIER:
            parts.append(DEWEY_MODIFIER[token])
        else:
            parts.extend((0, ord(token) - ord('a') + 1))
    return parts, nb


def _make_assignments(lines):
    """Read assignments in file order with their enclosing make branches."""
    stack = []
    for line in lines:
        cond = COND_RE.match(line)
        if cond:
            word, expr = cond[1], cond[2].strip()
            if word in ('if', 'ifdef', 'ifndef'):
                stack.append(((word, expr),))
            elif word in ('elif', 'else') and stack:
                stack[-1] += ((word, expr),)
            elif word == 'endif' and stack:
                stack.pop()
        else:
            assignment = MAKE_ASSIGN.match(line)
            if assignment:
                yield tuple(stack), *assignment.groups()


def _bounds_in_scope(rows, scope, variable):
    """Evaluate local assignments in this branch. None means no static proof."""
    values = {}
    immediate = set()
    for branch, name, operator, rhs in rows:
        if branch != scope[:len(branch)] or (operator == '?=' and name in values):
            continue
        if operator == '!=':
            values[name] = None
            immediate.discard(name)
        elif operator == '+=':
            previous = values.get(name, '')
            extra = expand(rhs, values, symbolic=True) if name in immediate else rhs
            values[name] = None if previous is None or extra is None else previous + ' ' + extra
        elif operator == ':=':
            values[name] = expand(rhs, values, symbolic=True)
            immediate.add(name)
        else:
            values[name] = rhs
            immediate.discard(name)
    # An external package prefix can identify the same provider on both sides.
    # ABI_FLOOR still requires a numeric version after expansion.
    words = expand(values.get(variable, ''), values, symbolic=True)
    if words is None:
        return None
    result = {}
    for word in words.split():
        match = ABI_FLOOR.fullmatch(word)
        if not match:
            return None
        name, operator, version = match.groups()
        parts, nb = _abi_version(version)
        bound = (parts, nb, operator == '>')
        if name not in result or _stricter(bound, result[name]):
            result[name] = bound
    return result


def _stricter(left, right):
    # Dewey compares missing components as zero, then nb. For equal versions
    # an exclusive lower bound is stricter than an inclusive one.
    for a, b in zip_longest(left[0], right[0], fillvalue=0):
        if a != b:
            return a > b
    return left[1:] > right[1:]


def _raised_abi_floor(old, new):
    before, after = list(_make_assignments(old)), list(_make_assignments(new))
    def abi_scopes(rows):
        return {(path, name) for path, name, _, _ in rows if name.startswith('BUILDLINK_ABI_DEPENDS.')}

    old_scopes, new_scopes = abi_scopes(before), abi_scopes(after)
    scopes = old_scopes | new_scopes
    covered = set()
    for side in (old_scopes, new_scopes):
        for path, name in side:
            if not path or path[-1][-1][0] != 'else':
                continue
            arms = path[-1]
            if all((path[:-1] + (arms[:i],), name) in side for i in range(1, len(arms) + 1)):
                # Every arm assigns the variable. Compare the effective branches.
                covered.add((path[:-1], name))
    for scope, var in scopes - covered:
        if any((scope, var) not in side and any(name == var and path != scope[:len(path)]
                                                for path, name in side)
               for side in (old_scopes, new_scopes)):
            # A changed condition alone does not prove a higher floor.
            continue
        previous = _bounds_in_scope(before, scope, var)
        current = _bounds_in_scope(after, scope, var)
        if previous is not None and current is not None and any(
                not previous or (name in previous and _stricter(bound, previous[name]))
                for name, bound in current.items()):
            return True
    return False


def _ignored(rel):
    name = rel.rsplit('/', 1)[-1]
    return name.endswith('.md') or name.startswith('README') or '/tests/' in '/' + rel


def bookkeeping(tree, base):
    """Return findings for revision bumps since BASE that change nothing installed."""
    root = tree.roots[0]
    top = Path(_git(root, 'rev-parse', '--show-toplevel').decode().strip()).resolve()
    inside = root.resolve().relative_to(top).as_posix()
    names = (_git(top, 'diff', '--name-only', '--no-renames', base, '--', inside or '.') +
             _git(top, 'ls-files', '--others', '--exclude-standard', '--', inside or '.')).decode().split('\n')
    changed = {}
    for name in filter(None, names):
        rel = Path(name).relative_to(inside).as_posix() if inside not in ('', '.') else name
        try:
            old = _git(top, 'show', '%s:%s' % (base, name)).decode('utf-8', 'replace')
        except subprocess.CalledProcessError:
            old = ''
        path = top / name
        new = path.read_text(encoding='utf-8', errors='replace') if path.is_file() else ''
        changed[rel] = (old, new)

    @functools.lru_cache(maxsize=None)
    def statements(rel, side):
        if rel in changed:
            return _statements(changed[rel][side])
        path = tree.resolve(rel)
        return _statements(path.read_text(encoding='utf-8', errors='replace')) if path else []

    def recipe_lines(rel, side, parents=()):
        """Follow literal recipe includes in order, including shared version files."""
        for line in statements(rel, side):
            include = INC_RE.match(line)
            if include:
                target = _recipe_include(rel, include)
                # Check each provider buildlink separately.
                if target and not target.endswith('/buildlink3.mk') and target not in (*parents, rel):
                    yield from recipe_lines(target, side, (*parents, rel))
            else:
                yield line

    def inputs(rel, side):
        # Do not count a revision or its conditional wrapper in a shared file.
        return [line for line in recipe_lines(rel, side)
                if not REV_RE.match(line) and not COND_RE.match(line)]

    patch_dirs = {os.path.dirname(path) for path in changed
                  if os.path.basename(path).startswith('patch-') and not _ignored(path)}

    def shared_patch_changed(rel):
        # PATCHDIR is relative to the package, including in shared recipes.
        for line in recipe_lines(rel, 1):
            match = SET_RE.match(line)
            if match and match[1] == 'PATCHDIR' and match[2]:
                path = match[2].replace('${.CURDIR}', '.')
                if '$' not in path and os.path.normpath(os.path.join(os.path.dirname(rel), path)) in patch_dirs:
                    return True
        return False

    @functools.lru_cache(maxsize=None)
    def raised(rel):
        old, new = list(recipe_lines(rel, 0)), list(recipe_lines(rel, 1))
        return old != new and _raised_abi_floor(old, new)

    def includes(rel, seen):
        """Collect the recipe fragments and buildlinks reachable from REL."""
        if rel in seen:
            return
        seen.add(rel)
        for line in statements(rel, 1):
            include = INC_RE.match(line)
            if include:
                target = _recipe_include(rel, include)
                if target:
                    includes(target, seen)

    findings = []
    for rel, (old, new) in sorted(changed.items()):
        if _ignored(rel):
            continue
        old_lines, new_lines = _statements(old), _statements(new)
        new_marks = _base_marks(new)
        removed, added, marks = [], [], []
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False).get_opcodes():
            if tag != 'equal':
                removed += old_lines[i1:i2]
                added += new_lines[j1:j2]
                marks += new_marks[j1:j2]
        old_rev = [m.group(1) for m in map(REV_RE.match, removed) if m]
        new_rev = [(m.group(1), mark) for m, mark in zip(map(REV_RE.match, added), marks) if m]
        bumps = [value for i, (value, mark) in enumerate(new_rev)
                 if not mark and (i >= len(old_rev) or not (value.isdigit() and old_rev[i].isdigit()) or
                                  int(value) > int(old_rev[i]))]
        if not bumps:
            continue
        directory = rel.rsplit('/', 1)[0]
        # A conditional around a new revision is part of that revision.
        if any(not REV_RE.match(line) and not COND_RE.match(line) for line in removed + added):
            continue
        if any(other != rel and (other + '/').startswith(directory + '/') and not _ignored(other) and
               (not other.endswith(('Makefile', '.mk')) or _statements(changed[other][0]) != _statements(changed[other][1]))
               for other in changed):
            continue
        if inputs(rel, 0) != inputs(rel, 1) or (patch_dirs and shared_patch_changed(rel)):
            continue
        seen = set()
        for recipe in [rel] + [d + '/' + n for d in [directory] for n in ('Makefile', 'Makefile.common', 'options.mk')]:
            includes(recipe, seen)
        if any(raised(path) for path in seen if path.endswith('/buildlink3.mk')):
            continue
        findings.append('%s: PKGREVISION %s is a bookkeeping bump: nothing that the package installs changed '
                        'since %s (no recipe change, no raised BUILDLINK_ABI_DEPENDS of a provider)'
                        % (rel, bumps[0], base))
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('tree', nargs='+', type=Path,
                        help='pkgsrc trees, the first one overriding the next')
    parser.add_argument('--base', metavar='REV',
                        help='also reject revision bumps since this git revision that change nothing installed')
    args = parser.parse_args(argv)
    tree = Tree(args.tree)
    # A wrong path would otherwise be checked as an empty tree and pass.
    for root in tree.roots:
        if not root.is_dir():
            parser.error('%s is not a directory' % root)
        if not any('mk/misc/category.mk' not in path.read_text(errors='replace')
                   for path in root.glob('[!.]*/*/Makefile')):
            # A category Makefile one level down means the parent of a tree.
            parser.error('%s has no CATEGORY/PACKAGE/Makefile; '
                         'give the pkgsrc directory' % root)
    findings = check(tree)
    if args.base:
        findings += bookkeeping(tree, args.base)
    for finding in findings:
        print(finding)
    if findings:
        print('FAIL: %d revision findings' % len(findings), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
