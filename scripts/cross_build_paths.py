#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Normalize known build-local paths in pkgsrc make input identities.

Callers provide absolute, relocatable roots and stable tokens. Unknown paths
stay unchanged. Target runtime prefixes must not be passed as relocatable roots.
"""
from collections.abc import Mapping
from functools import lru_cache
import os
import re


_MAKE_JOBS = re.compile(r'^(?:MAKE_JOBS(?:\.[A-Za-z0-9_+./-]+)?|_EMBER_TARGET_JOBS)$')
_MAKE_ASSIGNMENT = re.compile(r'^\s*([A-Za-z0-9_+./-]+)\s*(?:\?=|\+=|:=|!=|=)')
_OBJECT_DIRECTORY = re.compile(r'WRKOBJDIR\s*(?:\?=|:=|=)\s*(/[^$\s\\]+)')
_JOB_FLAG = re.compile(r'(?<!\S)-j(?:\s*\d+)?(?=\s|$)')
_LONG_JOB_FLAG = re.compile(r'(?<!\S)--jobs(?:=|\s+)\d+(?=\s|$)')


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
        before = r'(^|(?<=-I)|(?<=-L)|(?<=-B)|(?<=-isystem)|(?<=--sysroot=)|(?<=[=|:\s,;\'\")([\]{}]))'
        after = r'(?=/|$|[\s=|:,;\'"\)\]}]|\\(?=[\s;,:]))'
        result.append((path, token, re.compile(before + re.escape(path) + after)))
    return tuple(sorted(result, key=lambda item: len(item[0]), reverse=True))


def normalize_path(value: str, roots: Mapping[str, str]) -> str:
    """Replace explicit known roots in path-bearing text with stable tokens.

    Match only whole path components. This handles ordinary values, quoted
    paths, `-I`/`-L`/`-B` arguments, `-isystem` arguments and path-map values
    followed by `=`. It does not discover roots or normalize arbitrary paths.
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


def normalize_makefile(text: str, roots: Mapping[str, str], *,
                       config_roots: Mapping[str, str] | None = None) -> list[str]:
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
        assignment = _MAKE_ASSIGNMENT.match(line)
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
        normalized.append(line)
    return normalized


def normalize_job_value(value: str) -> str:
    """Remove only make job-count flags from a command/environment value."""
    if not isinstance(value, str):
        raise TypeError('job-bearing value must be text')
    return _without_job_flags(value)
