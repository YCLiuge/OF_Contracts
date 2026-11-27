"""Check the published native protocol snapshot with Python 3.11+ (stdlib only)."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


NATIVE = Path(__file__).resolve().parents[1] / "v1" / "native"


def verify_native(directory: Path) -> int:
    profile = json.loads((directory / "native-profile.json").read_text(encoding="utf-8"))
    registry = (directory / "messages.csv").read_bytes()
    schema = (directory / "net.proto").read_bytes()
    if not registry.endswith(b"\n") or not schema.endswith(b"\n") or b"\r" in schema:
        raise ValueError("messages.csv and net.proto require LF, including the last line")

    declarations = set(re.findall(r"^message (\w+) *\{", schema.decode("utf-8"), re.MULTILINE))
    names = set()
    counts = Counter()
    previous_id = 0
    for number, row in enumerate(registry[:-1].split(b"\n"), start=1):
        match = re.fullmatch(rb"([A-Za-z][A-Za-z0-9_]*(Req|Rsp|Notice)),([1-9][0-9]*)", row)
        if not match:
            raise ValueError(f"messages.csv line {number}: expected name,id")
        name = match[1].decode("ascii")
        message_id = int(match[3])
        if name in names or message_id <= previous_id:
            raise ValueError(f"messages.csv line {number}: duplicate name or IDs out of order")
        if name not in declarations:
            raise ValueError(f"net.proto has no top-level message named {name}")
        previous_id = message_id
        names.add(name)
        counts[match[2].decode("ascii")] += 1

    if dict(counts) != profile["registry"]["counts"]:
        raise ValueError("registry counts differ from native-profile.json")
    if sha256(registry).hexdigest() != profile["registry"]["sha256"]:
        raise ValueError("registry SHA-256 differs from native-profile.json")
    if sha256(schema).hexdigest() != profile["protobuf"]["schema_sha256_lf"]:
        raise ValueError("protobuf schema SHA-256 differs from native-profile.json")
    return len(names)


if __name__ == "__main__":
    try:
        print(f"Native registry, message declarations and digests OK ({verify_native(NATIVE)} messages)")
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
