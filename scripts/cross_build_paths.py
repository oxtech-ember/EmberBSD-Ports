#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Normalize known build-local paths in pkgsrc make input identities.

Callers provide absolute, relocatable roots and stable tokens. Unknown paths
stay unchanged. Target runtime prefixes must not be passed as relocatable roots.
"""
from collections.abc import Mapping
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import shlex


_MAKE_JOBS = re.compile(r'^(?:MAKE_JOBS(?:\.[A-Za-z0-9_+./-]+)?|_EMBER_TARGET_JOBS)$')
_OBJECT_DIRECTORY = re.compile(r'WRKOBJDIR\s*(?:\?=|:=|=)\s*(/[^$\s\\]+)')
_JOB_FLAG = re.compile(r'(?<!\S)-j(?:\s*\d+)?(?=\s|$)')
_LONG_JOB_FLAG = re.compile(r'(?<!\S)--jobs(?:=|\s+)\d+(?=\s|$)')
MAKE_ASSIGNMENT = re.compile(r'^\s*([A-Za-z0-9_+./-]+)\s*(\?=|\+=|:=|!=|=)(.*)$')
BUILD_PATH_TOKENS = {
    'MAKECONF': '@MAKECONF@',
    'EMBERBSD_HOST_MAKECONF': '@HOST_MAKECONF@',
    'EMBERBSD_NATIVE_TOOLSET_MAKECONF': '@NATIVE_TOOLSET_MAKECONF@',
    'WRKOBJDIR': '@WRKOBJDIR@', 'DISTDIR': '@DISTDIR@',
    'PACKAGES': '@PACKAGES@', 'PKG_DBDIR': '@PKG_DBDIR@',
    'EMBERBSD_BUILD_ROOT': '@BUILD_ROOT@', 'BUILD_ROOT': '@BUILD_ROOT@',
    'EMBERBSD_HOST_PREFIX': '@HOST_PREFIX@', 'HOST_PREFIX': '@HOST_PREFIX@',
    'EMBERBSD_CROSS_HOST_PREFIX': '@HOST_PREFIX@', 'CROSS_HOST_PREFIX': '@HOST_PREFIX@',
    'EMBERBSD_CROSS_SYSROOT': '@SYSROOT@', 'SYSROOT': '@SYSROOT@',
    'EMBERBSD_CROSS_TOOLS': '@CROSS_TOOLS@',
    'EMBERBSD_SDK_SOURCE': '@SDK_SOURCE@', 'SDK_SOURCE': '@SDK_SOURCE@',
    'EMBERBSD_CACHE_ROOT': '@CACHE_ROOT@',
    'EMBERBSD_NATIVE_CXX_BINDING_RECORD': '@NATIVE_CXX_BINDING_RECORD@',
    'EMBERBSD_NATIVE_CXX_STAGE_ROOT': '@NATIVE_CXX_STAGE_ROOT@',
    'NATIVE_TOOLSET_MAKECONF': '@NATIVE_TOOLSET_MAKECONF@',
    'HOST_MAKECONF': '@HOST_MAKECONF@',
    'TMPDIR': '@TMPDIR@', 'TMP': '@TMP@', 'TEMP': '@TMP@',
}
RELOCATABLE_MAKE_PATHS = frozenset(BUILD_PATH_TOKENS)
MAKECONF_DIR_TOKEN = '@MAKECONF_DIR@'
MAKECONF_PROFILE_TOKEN = '@MAKECONF_PROFILE@'


def add_makeconf_directory_roots(makeconf: str, roots: dict[str, str]) -> None:
    """Add MAKECONF and its recognized profile parent, preserving exact roots."""
    if not isinstance(makeconf, str) or not os.path.isabs(makeconf):
        return
    directories = {os.path.dirname(os.path.normpath(makeconf)),
                   os.path.dirname(os.path.realpath(makeconf))}
    for directory in directories:
        if directory != os.path.sep:
            resolved = os.path.realpath(directory)
            if resolved != os.path.sep:
                roots.setdefault(directory, MAKECONF_DIR_TOKEN)
                roots.setdefault(resolved, MAKECONF_DIR_TOKEN)
    path = Path(os.path.realpath(makeconf))
    if path.name == 'mk.conf' and path.parent.name == 'cross':
        profile_dir = path.parent.parent
        # Recognize only profiles/<name>/cross/mk.conf with a sibling parent
        # mk.conf. Arbitrary parents such as /usr, / or HOME stay literal.
        if (profile_dir.parent.name == 'profiles' and profile_dir.name and
                (profile_dir / 'mk.conf').is_file()):
            roots.setdefault(str(profile_dir), MAKECONF_PROFILE_TOKEN)
            roots.setdefault(str(profile_dir.resolve()), MAKECONF_PROFILE_TOKEN)


@lru_cache(maxsize=32)
def _compiled_roots(items):
    result = []
    for path, token in items:
        if not isinstance(path, str) or not os.path.isabs(path):
            raise ValueError('normalization roots must be absolute paths')
        if not isinstance(token, str) or not token:
            raise ValueError('normalization tokens must be nonempty strings')
        path = os.path.normpath(path)
        if path == os.path.sep:
            raise ValueError('the filesystem root cannot be normalized')
        before = r'(^|(?<=-I)|(?<=-L)|(?<=-B)|(?<=-isystem)|(?<=-isysroot)|(?<=-iquote)|(?<=-idirafter)|(?<=-include)|(?<=--sysroot=)|(?<=[=|:\s,;\'\")([\]{}]))'
        after = r'(?=/|$|[\s=|:,;\'"\)\]}]|\\(?=[\s;,:]))'
        result.append((path, token, re.compile(before + re.escape(path) + after)))
    return tuple(sorted(result, key=lambda item: len(item[0]), reverse=True))


def normalize_path(value: str, roots: Mapping[str, str]) -> str:
    """Replace explicit known roots in path-bearing text with stable tokens.

    Match only whole path components. This handles ordinary values, quoted
    paths, `-I`/`-L`/`-B`, `-isystem`, `-isysroot`, `-iquote`, `-idirafter`
    and `-include` arguments, plus path-map values followed by `=`. It does
    not discover roots or normalize arbitrary paths.
    """
    if not isinstance(value, str):
        raise TypeError('path-bearing value must be text')
    if '/' not in value:
        return value
    if not isinstance(roots, Mapping):
        raise TypeError('roots must map absolute paths to stable tokens')
    compiled = _compiled_roots(tuple(roots.items()))
    for path, token, pattern in compiled:
        if path not in value:
            continue
        value = pattern.sub(lambda match: match.group(1) + token, value)
    return value


def normalize_search_path(value: str, roots: Mapping[str, str], *, keep=(), ambient=(),
                          exclude_roots=()) -> str:
    """Normalize roots, drop unknown inherited entries, and retain selected additions."""
    if not isinstance(value, str):
        raise TypeError('search path must be text')
    selected = {os.path.normpath(path) for path in keep if isinstance(path, str) and path}
    inherited = {os.path.normpath(path) for path in ambient if isinstance(path, str) and path}
    excluded = tuple(Path(path).resolve() for path in exclude_roots)
    result = []
    for entry in value.split(os.pathsep):
        if not entry:
            continue
        if excluded:
            try:
                resolved = Path(entry).resolve()
            except (OSError, RuntimeError):
                resolved = Path(os.path.abspath(entry))
            if any(resolved == root or root in resolved.parents for root in excluded):
                continue
        normalized = normalize_path(entry, roots)
        path = os.path.normpath(entry)
        if normalized != entry or path in selected or path not in inherited:
            if normalized not in result:
                result.append(normalized)
    return os.pathsep.join(result)


def _logical_lines(text):
    lines, pending = [], []
    for raw in text.split('\n'):
        pending.append(raw)
        if raw.rstrip().endswith('\\'):
            continue
        lines.append('\n'.join(pending))
        pending = []
    if pending:
        lines.append('\n'.join(pending))
    return lines


def _without_make_comment(line):
    """Remove an unescaped make comment while preserving escaped `#`."""
    for index, char in enumerate(line):
        if char != '#':
            continue
        backslashes = 0
        cursor = index - 1
        while cursor >= 0 and line[cursor] == '\\':
            backslashes += 1
            cursor -= 1
        if backslashes % 2 == 0:
            return line[:index]
    return line


def _without_shell_comment(line):
    """Remove shell comments without changing quoted or embedded `#` data."""
    quote = None
    escaped = False
    for index, char in enumerate(line):
        if escaped:
            escaped = False
            continue
        if char == '\\' and quote != "'":
            escaped = True
            continue
        if quote:
            if char == quote:
                quote = None
            continue
        if char in ('"', "'"):
            quote = char
            continue
        if char == '#' and (index == 0 or line[index - 1].isspace()):
            return line[:index]
    return line


def _without_job_flags(value):
    value = _JOB_FLAG.sub(' ', value)
    value = _LONG_JOB_FLAG.sub(' ', value)
    return re.sub(r'[ \t]+', ' ', value).strip()


def package_makefile_text(path: Path, pkgsrc: Path, text: str) -> str:
    """The export selects available packages before bmake evaluates a recipe."""
    if path.name != 'EMBERBSD-VERSIONS.MK' or path.parent != pkgsrc:
        return text
    # Only the literal selection lists are independent of the kept recipes.
    # Retain the entire include if it ever gains executable Make statements.
    for line in text.splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        if not re.fullmatch(r'EMBERBSD_VERSION_(?:FAMILIES|DEPENDENTS)\+=[ \t]+[^$\\\s#]+[ \t]*', line):
            return text
    return ''


def normalize_makefile(text: str, roots: Mapping[str, str], *,
                       config_roots: Mapping[str, str] | None = None,
                       relocatable_variables=(), config_exclusions=()) -> list[str]:
    """Return significant, path-normalized Make statements.

    Blank and full or inline comments do not affect the result. Direct
    MAKE_JOBS assignments and job-count flags in `.MAKEFLAGS` do not identify
    package artifacts. A literal WRKOBJDIR in the build configuration can
    replace the default storage path. Keep expressions and recipe settings.
    """
    if not isinstance(text, str):
        raise TypeError('makefile text must be text')
    normalized = []
    for raw in _logical_lines(text):
        if raw.startswith('\t'):
            command = _without_shell_comment(raw.rstrip()).strip()
            if command:
                normalized.append('\t' + normalize_path(command, roots))
            continue
        line = _without_make_comment(raw).strip()
        if not line:
            continue
        assignment = MAKE_ASSIGNMENT.match(line)
        if assignment and _MAKE_JOBS.fullmatch(assignment.group(1)):
            continue
        if config_roots and assignment and assignment.group(1) == 'WRKOBJDIR':
            directory = _OBJECT_DIRECTORY.fullmatch(line)
            if directory and config_roots.get(directory.group(1)) == '@WRKOBJDIR@':
                continue
        if line.startswith('.MAKEFLAGS'):
            line = _without_job_flags(line)
            if not line or line == '.MAKEFLAGS:':
                continue
        line = normalize_path(line, roots)
        if assignment:
            name, operator, _ = assignment.groups()
            if name in relocatable_variables:
                # Use the declared variable as the graph token for a literal
                # storage path that has no more specific root.
                if line[assignment.start(3):].lstrip().startswith('/'):
                    line = name + operator + '@' + name + '@'
            elif (config_roots and config_roots is not roots and
                  name not in config_exclusions and not name.startswith('FILESDIR.')):
                line = normalize_path(line, config_roots)
        normalized.append(line)
    return normalized


def normalize_job_value(value: str) -> str:
    """Remove only make job-count flags from a command/environment value."""
    if not isinstance(value, str):
        raise TypeError('job-bearing value must be text')
    return _without_job_flags(value)


@lru_cache(maxsize=4)
def _cargo_registry(path, stamp):
    # Read each registry once during a graph export.
    records = json.loads(path.read_bytes())
    if not isinstance(records, dict):
        raise ValueError(f'invalid crate patch registry: {path}')
    return records


def cargo_patch_inputs(directory, values):
    """Return the records and files selected for this recipe, plus the local index."""
    fields = shlex.split(values.get('EMBERBSD_CARGO_PATCH_INPUTS', ''))
    if not fields:
        return {}, (), None
    if len(fields) < 2 or fields[1] not in ('selected', 'vendor'):
        raise ValueError('invalid Cargo patch selection')
    root = (directory / fields[0]).resolve(strict=True)
    registry = root / 'registry.json'
    info = registry.stat()
    records = _cargo_registry(registry, (info.st_dev, info.st_ino, info.st_size,
                                         info.st_mtime_ns, info.st_ctime_ns))
    names = set(fields[2:])
    if fields[1] == 'vendor':
        # The implicit set applies only to crates present in the vendor tree.
        names = names.intersection(records) if names else set(records)
    selected, files = {}, set()
    for name in sorted(names):
        record = records.get(name)
        patch = record.get('patch') if isinstance(record, dict) else None
        if not isinstance(patch, str) or not patch or Path(patch).name != patch:
            raise ValueError('invalid crate patch record: ' + name)
        path = root / patch
        if path.is_symlink() or not path.is_file():
            raise ValueError('invalid crate patch file: ' + str(path))
        files.add(path)
        selected[name] = record
    return selected, files, registry
