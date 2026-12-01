"""Recall and verify an exact decision from a disposable Castle palace."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HOST = "pipeline-demo"
NOTE = "Atlas chose SQLite for the offline cache so a fresh worker needs no database server.\n"


def memory(castle, palace, action, **request):
    completed = subprocess.run(
        [castle, "--palace", str(palace), "memory", action, "--input", "-"],
        input=json.dumps(request) + "\n",
        capture_output=True,
        encoding="utf-8",
        env={**os.environ, "CASTLE_BRAIN_HOST": HOST},
        timeout=15,
    )
    if completed.returncode:
        raise SystemExit(completed.stdout or completed.stderr or "Castle command failed.")
    result = json.loads(completed.stdout)
    if result["status"] != "ok":
        raise SystemExit(f"Castle {action} returned {result['status']}: {result.get('reason')}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--castle", default="castle", help="Path to the installed castle command")
    args = parser.parse_args()
    if sys.platform != "darwin":
        parser.exit(2, "This example requires Castle's supervised memory runtime on macOS.\n")

    with TemporaryDirectory(prefix="castle-pipeline-") as directory:
        palace = Path(directory).resolve()
        policy = palace / ".brain" / "hosts" / HOST / "policy.json"
        policy.parent.mkdir(parents=True, mode=0o700)
        with os.fdopen(os.open(policy, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as stream:
            json.dump({"allow_local_sources": True}, stream)

        receipt = memory(
            args.castle,
            palace,
            "remember",
            protocol_version=1,
            request_id="atlas-decision",
            text=NOTE,
        )
        hits = memory(args.castle, palace, "recall", query="SQLite", limit=1)["sources"]
        if not hits or hits[0]["id"] not in receipt["ids"]:
            raise SystemExit("Recall did not return the saved decision.")
        source = hits[0]
        page = memory(
            args.castle,
            palace,
            "read",
            protocol_version=1,
            source_id=source["id"],
            expected_hash=source["hash"],
        )
        digest = hashlib.sha256(page["text"].encode("utf-8")).hexdigest()
        if not page["complete"] or page["text"] != NOTE or source["hash"] != digest:
            raise SystemExit("The returned text does not match the saved decision.")
        print(json.dumps({"source_id": source["id"], "sha256": digest, "quote": page["text"]}))


if __name__ == "__main__":
    main()
