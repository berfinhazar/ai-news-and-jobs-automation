"""Check an n8n workflow export without connecting to n8n."""

import argparse
import json
from pathlib import Path


def validate_workflow(workflow):
    if not isinstance(workflow, dict) or not isinstance(workflow.get("nodes"), list):
        return ["Expected an export with a nodes list."]
    if not workflow["nodes"]:
        return ["The export contains no nodes."]
    failures = []
    node_names = set()
    for index, node in enumerate(workflow["nodes"], start=1):
        name = node.get("name") if isinstance(node, dict) else None
        if not isinstance(name, str) or not name.strip():
            failures.append(f"Node {index} has no name.")
            continue
        if name in node_names:
            failures.append(f"Duplicate node name: {name}")
        node_names.add(name)
    connections = workflow.get("connections")
    if not isinstance(connections, dict):
        return failures + ["Expected a connections object."]

    for source, outputs in connections.items():
        if source not in node_names:
            failures.append(f"Unknown connection source: {source}")
        if not isinstance(outputs, dict):
            failures.append(f"Invalid output configuration: {source}")
            continue
        for output, ports in outputs.items():
            if not isinstance(ports, list):
                failures.append(f"Invalid output ports: {source}.{output}")
                continue
            for port in ports:
                if port is None:
                    continue
                if not isinstance(port, list):
                    failures.append(f"Invalid output port: {source}.{output}")
                    continue
                for edge in port:
                    target = edge.get("node") if isinstance(edge, dict) else None
                    if not isinstance(target, str) or target not in node_names:
                        failures.append(f"Unknown target from {source}: {target}")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export_file", type=Path)
    args = parser.parse_args()
    try:
        workflow = json.loads(args.export_file.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        parser.exit(1, f"{error}\n")

    failures = validate_workflow(workflow)
    if failures:
        parser.exit(1, "\n".join(failures) + "\n")
    print(f"Workflow export checked: {args.export_file}")


if __name__ == "__main__":
    main()
