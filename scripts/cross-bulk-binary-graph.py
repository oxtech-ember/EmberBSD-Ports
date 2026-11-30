#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Project a locked cross-bulk graph around verified installed binaries."""

import argparse
import json
import os
from pathlib import Path
import sys


def lines(path):
    return Path(path).read_text(encoding="utf-8").splitlines()


def pairs(path):
    result = {}
    for number, row in enumerate(lines(path), 1):
        fields = row.split()
        if not fields or fields[0].startswith("#"):
            continue
        if len(fields) != 2:
            raise ValueError(f"{path}:{number}: expected two fields")
        if fields[0] in result and result[fields[0]] != fields[1]:
            raise ValueError(f"{path}:{number}: conflicting package identity")
        result[fields[0]] = fields[1]
    return result


def write_lines(path, values):
    destination = Path(path)
    temporary = destination.with_name(destination.name + ".tmp")
    temporary.write_text("".join(value + "\n" for value in values), encoding="utf-8")
    os.replace(temporary, destination)


def prepare(args):
    selected = pairs(args.selection)
    packages = pairs(args.packages)
    installed = set(lines(args.installed))
    locks = json.loads(Path(args.locks).read_text(encoding="utf-8"))
    if not isinstance(locks, list):
        raise ValueError("stage lock list is not an array")
    workdirs = {}
    for entry in locks:
        if not isinstance(entry, dict) or not {"root", "work", "node"} <= set(entry):
            continue
        node, work = entry["node"], entry["work"]
        if not isinstance(node, str) or not isinstance(work, str):
            raise ValueError("invalid stage lock node or work path")
        workdirs[node] = work

    candidates = []
    for node, name in selected.items():
        work = workdirs.get(node)
        if (not node.endswith("@native") and packages.get(node) == name and
                name in installed and work is not None):
            if any(char in node + work for char in "\t\r\n"):
                raise ValueError("stage path contains a TSV separator")
            candidates.append(f"{node}\t{work}")
    write_lines(args.output, sorted(set(candidates)))
    return len(candidates)


def read_edges(path):
    edges = []
    for number, row in enumerate(lines(path), 1):
        fields = row.split()
        if len(fields) != 2:
            raise ValueError(f"{path}:{number}: expected dependency and consumer")
        edges.append((fields[0], fields[1]))
    return edges


def project(args):
    order = [row.split()[0] for row in lines(args.order) if row.split()]
    edges = read_edges(args.edges)
    nodes = set(order)
    if not nodes:
        raise ValueError("cross-bulk order is empty")
    if any(dependency not in nodes or consumer not in nodes for dependency, consumer in edges):
        raise ValueError("cross-bulk edge names a node outside the order")
    roots = set()
    for row in lines(args.roots):
        fields = row.split()
        if fields and not fields[0].startswith("#"):
            roots.add(fields[0])
    if not roots or not roots <= nodes:
        raise ValueError("saved root list names a node outside the order")

    locked_workdirs = set(lines(args.manifest))
    candidates = set()
    for row in lines(args.candidates):
        fields = row.split("\t")
        if len(fields) != 2:
            raise ValueError(f"{args.candidates}: expected package path and locked work path")
        node = fields[0]
        if node not in nodes or node.endswith("@native"):
            raise ValueError(f"invalid binary target candidate: {node}")
        # The supervisor has already acquired these locks. Intersect in this
        # single pass instead of rereading its manifest for every candidate.
        if fields[1] in locked_workdirs:
            candidates.add(node)

    target_build = set()
    if args.target_build_edges:
        try:
            target_build = set(read_edges(args.target_build_edges))
        except FileNotFoundError:
            pass  # Keep all target dependencies if the saved order has no edge kinds.
    projected_edges = []
    cut_native = cut_target = 0
    for dependency, consumer in edges:
        if consumer in candidates and dependency != consumer:
            if dependency.endswith("@native"):
                cut_native += 1
                continue
            if (dependency, consumer) in target_build:
                cut_target += 1
                continue
        projected_edges.append((dependency, consumer))

    dependencies = {}
    for dependency, consumer in projected_edges:
        dependencies.setdefault(consumer, []).append(dependency)
    keep = set(roots)
    pending = list(roots)
    while pending:
        consumer = pending.pop()
        for dependency in dependencies.get(consumer, ()):
            if dependency not in keep:
                keep.add(dependency)
                pending.append(dependency)

    final_order = [node for node in order if node in keep]
    final_edges = [(dependency, consumer) for dependency, consumer in projected_edges
                   if dependency in keep and consumer in keep]
    write_lines(args.output_order, final_order)
    write_lines(args.output_edges, [f"{dependency} {consumer}" for dependency, consumer in final_edges])
    write_lines(args.projected, sorted(candidates & keep))
    print(f"Binary graph projection: {len(candidates)} installed targets; "
          f"cut {cut_native} native edges and {cut_target} target build edges")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    select = subparsers.add_parser("prepare", help="match exact selected packages to installed and locked stages")
    select.add_argument("--selection", required=True)
    select.add_argument("--packages", required=True)
    select.add_argument("--installed", required=True)
    select.add_argument("--locks", required=True)
    select.add_argument("--output", required=True)
    build = subparsers.add_parser("project", help="remove build-only dependencies of verified target binaries")
    build.add_argument("--roots", required=True)
    build.add_argument("--order", required=True)
    build.add_argument("--edges", required=True)
    build.add_argument("--target-build-edges", help="target build-only edges from the saved order")
    build.add_argument("--candidates", required=True)
    build.add_argument("--manifest", required=True)
    build.add_argument("--output-order", required=True)
    build.add_argument("--output-edges", required=True)
    build.add_argument("--projected", required=True)
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            count = prepare(args)
            print(f"Binary graph candidates: {count} exact installed package identities")
            return 0
        return project(args)
    except (OSError, UnicodeError, ValueError, json.JSONDecodeError) as error:
        print(f"cross-bulk binary graph: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
