#!/usr/bin/env python3
"""Impact analysis over the product graph.

Shows the entities that reference the given IDs — what must be reviewed when
they change. By default only direct dependents are listed; --transitive follows
the chain (useful for depends_on links, noisy for shared rules). Use --upstream
for the reverse: what the given IDs depend on.

    python validators/impact.py examples/autonomous-agent-purchase REQ-008
    python validators/impact.py examples/autonomous-agent-purchase REQ-007 --transitive
    python validators/impact.py examples/autonomous-agent-purchase SC-009 --upstream --format json
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import deque

from spec import PREFIXES, load
from validate_traceability import reference_graph


def impact(spec, ids: list[str], upstream: bool = False, transitive: bool = False) -> dict[str, dict]:
    outgoing, incoming = reference_graph(spec)
    edges = outgoing if upstream else incoming
    result: dict[str, dict] = {}
    queue = deque((i, 0) for i in ids)
    seen = set(ids)
    while queue:
        node, depth = queue.popleft()
        if depth >= 1 and not transitive:
            continue
        for neighbour in sorted(edges.get(node, ())):
            if neighbour in seen:
                continue
            seen.add(neighbour)
            entity = spec.entities[neighbour]
            result[neighbour] = {"kind": entity.kind, "title": entity.title, "file": entity.file,
                                 "depth": depth + 1, "via": node}
            queue.append((neighbour, depth + 1))
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("product", help="Product directory containing product.yaml")
    parser.add_argument("ids", nargs="+", help="Entity IDs that are changing")
    parser.add_argument("--upstream", action="store_true", help="Show dependencies instead of dependents")
    parser.add_argument("--transitive", action="store_true", help="Follow references beyond direct neighbours")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args()

    spec = load(args.product)
    unknown = [i for i in args.ids if i not in spec.entities]
    if unknown:
        print("Unknown IDs: " + ", ".join(unknown), file=sys.stderr)
        sys.exit(2)
    result = impact(spec, args.ids, args.upstream, args.transitive)
    if args.format == "json":
        print(json.dumps(result, indent=2))
        return
    direction = "depend on" if args.upstream else "are affected by a change to"
    print(f"{len(result)} entities {direction} {', '.join(args.ids)}\n")
    order = list(PREFIXES.values())
    for kind in sorted({r['kind'] for r in result.values()}, key=order.index):
        print(kind.replace("_", " ").title())
        for entity_id, info in sorted(result.items()):
            if info["kind"] == kind:
                hop = "" if info["depth"] == 1 else f"  (via {info['via']})"
                print(f"  {entity_id:10} {info['title']}  — {info['file']}{hop}")
        print()


if __name__ == "__main__":
    main()
