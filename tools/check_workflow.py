"""Check an n8n workflow export without connecting to n8n."""

import argparse
import json
from pathlib import Path


def validate_workflow(workflow):
    if not isinstance(workflow, dict) or not isinstance(workflow.get("nodes"), list):
        return ["Expected an export with a nodes list."]
    if not workflow["nodes"]:
        return ["The export contains no nodes."]
    return []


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
