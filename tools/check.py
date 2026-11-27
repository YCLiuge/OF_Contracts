"""Validate OF-Contracts v0.1.0 response pairs offline against the published schemas."""
import argparse
import hashlib
import json
import sys
import unicodedata
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError
from referencing import Registry


ROOT = Path(__file__).resolve().parents[1]
REALM_MAX, CONTENT_MAX = 16 * 1024, 64 * 1024
DRAFT = "https://json-schema.org/draft/2020-12/schema"
VECTORS = {
    "empty": (0, "966bda111ed8bf464ddf84ffcab37106574b121fa69237ac2741517b0840e1bf"),
    "sample": (3, "71d7899558cdc9e893f355b532065567f62fa5f8339ee29521f3b78b0d868009"),
}


def distinct_keys(pairs):
    obj = {}
    for name, value in pairs:
        if name in obj:
            raise ValueError(f"duplicate JSON key: {name!r}")
        obj[name] = value
    return obj


def invalid_constant(token):
    raise ValueError(f"invalid JSON constant: {token}")


def parse(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=distinct_keys, parse_constant=invalid_constant)


def read_bounded(path, limit):
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"{path.name} exceeds {limit} bytes")
    return data


def load_schemas():
    folder = ROOT / "v1"
    spec = parse((folder / "openapi.json").read_bytes())
    if spec["openapi"] != "3.1.0" or spec["info"]["version"] != "0.1.0":
        raise ValueError("unexpected OpenAPI version")
    validators = {}
    for route, filename in (("realm", "realm.schema.json"), ("content", "catalog.schema.json")):
        operation = spec["paths"][f"/of-contracts/v1/{route}"]["get"]
        responses = operation["responses"]
        ref = responses["200"]["content"]["application/json"]["schema"]["$ref"]
        security = operation.get("security", spec.get("security", []))
        if ref not in {filename, "./" + filename} or "503" not in responses or security != []:
            raise ValueError(f"unexpected OpenAPI contract for {route}")
        schema = parse((folder / filename).read_bytes())
        if schema["$schema"] != DRAFT:
            raise ValueError(f"unexpected schema dialect in {filename}")
        Draft202012Validator.check_schema(schema)
        validators[route] = Draft202012Validator(schema, registry=Registry())
    return validators


def check_pair(validators, realm_raw, content_raw):
    if len(realm_raw) > REALM_MAX or len(content_raw) > CONTENT_MAX:
        raise ValueError("wire response exceeds byte limit")
    realm = parse(realm_raw)
    validators["realm"].validate(realm)
    if realm["content_manifest"] != hashlib.sha256(content_raw).hexdigest():
        raise ValueError("content_manifest does not match content response bytes")
    content = parse(content_raw)
    validators["content"].validate(content)
    if realm["contract_version"] != content["contract_version"]:
        raise ValueError("realm and content versions differ")
    ids = set()
    for row in content["items"]:
        if row["id"] in ids:
            raise ValueError(f"duplicate content ID: {row['id']}")
        ids.add(row["id"])
        fields = ("title", "text") if row["kind"] == "guide" else ("title",)
        for field in fields:
            value = row[field]
            if not value.strip() or (field == "title" and value != value.strip()):
                raise ValueError(f"invalid whitespace in {field}")
            if any(unicodedata.category(ch) in {"Cc", "Cs"} and not (field == "text" and ch == "\n") for ch in value):
                raise ValueError(f"invalid character in {field}")
    return len(ids)


def self_check(validators, realm, empty):
    def encode(value):
        return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("utf-8")

    guide = {"id": "tests.guide", "kind": "guide", "title": "示例", "text": "第一行\n第二行"}
    for name, raw in (
        ("changed bytes", empty + b" "),
        ("duplicate key", b'{"contract_version":"0.1.0","items":[],"items":[]}'),
        ("invalid constant", b'{"contract_version":"0.1.0","items":[],"extra":NaN}'),
        ("wrong version", encode({"contract_version": "0.1.1", "items": []})),
        ("duplicate ID", encode({"contract_version": "0.1.0", "items": [guide, guide]})),
        ("invalid title", encode({"contract_version": "0.1.0", "items": [dict(guide, title="x\n")]})),
        ("lone surrogate", encode({"contract_version": "0.1.0", "items": [dict(guide, text="\ud800")]})),
        ("oversized content", empty.ljust(CONTENT_MAX + 1)),
        ("oversized realm", empty),
    ):
        meta = dict(realm)
        if name != "changed bytes":
            meta["content_manifest"] = hashlib.sha256(raw).hexdigest()
        header = encode(meta)
        if name == "oversized realm":
            header = header.ljust(REALM_MAX + 1)
        try:
            check_pair(validators, header, raw)
        except (ValueError, ValidationError):
            continue
        raise RuntimeError(f"self-check accepted {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", nargs=2, metavar=("REALM", "CONTENT"), type=Path)
    args = parser.parse_args()
    validators = load_schemas()
    if args.pair:
        realm_path, content_path = args.pair
        count = check_pair(validators, read_bounded(realm_path, REALM_MAX), read_bounded(content_path, CONTENT_MAX))
        print(f"OK: {count} items")
        return
    for name, (expected_count, expected_digest) in VECTORS.items():
        folder = ROOT / "tests" / "vectors" / name
        header = read_bounded(folder / "realm.json", REALM_MAX)
        raw = read_bounded(folder / "content.json", CONTENT_MAX)
        count = check_pair(validators, header, raw)
        if count != expected_count or hashlib.sha256(raw).hexdigest() != expected_digest:
            raise ValueError(f"published response vector changed: {name}")
        if name == "empty":
            self_check(validators, parse(header), raw)
        elif parse((ROOT / "examples" / "catalog.json").read_bytes()) != parse(raw):
            raise ValueError("editable example and sample response differ")
        print(f"OK: {name}, {count} items")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError, TypeError, RecursionError, SchemaError, ValidationError) as exc:
        message = f"{exc.json_path}: {exc.message}" if isinstance(exc, ValidationError) else str(exc)
        print(f"FAIL: {message}", file=sys.stderr)
        sys.exit(1)
