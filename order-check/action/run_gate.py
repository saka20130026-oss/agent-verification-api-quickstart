"""Release gate for synthetic or redacted KRW order artifacts only."""
from datetime import datetime, timezone
import os
from pathlib import Path
import re
import sys

# Isolated mode does not search cwd or PYTHONPATH; load our own sibling module.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_order import decide, read_order, request_result


def order_file(raw_path):
    workspace = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    rel = Path(raw_path)
    if rel.is_absolute() or not rel.parts or ".." in rel.parts:
        raise ValueError("provide a path inside the repository")
    current = workspace
    for part in rel.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError("symlinks are not supported")
    if not current.is_file() or current.suffix != ".json":
        raise ValueError("missing JSON order fixture")
    payload = read_order(current)
    if set(payload) != {"currency", "items", "total_amount"} or payload["currency"] != "KRW":
        raise ValueError("use the documented KRW fixture format")
    if type(payload["total_amount"]) is not int or not isinstance(payload["items"], list):
        raise ValueError("invalid total or item list")
    def token_ok(value):
        return isinstance(value, str) and re.fullmatch(r"[\w.-]{1,64}", value) is not None
    mandatory = {"line_id", "sku", "quantity", "unit_price"}
    opt = {"discount_amount", "options"}
    for item in payload["items"]:
        if not isinstance(item, dict) or not mandatory <= item.keys() or item.keys() - (mandatory | opt):
            raise ValueError("unexpected line fields")
        if not all(token_ok(item[k]) for k in ("line_id", "sku")):
            raise ValueError("use synthetic IDs and SKUs")
        if any(type(item[k]) is not int for k in ("quantity", "unit_price", "discount_amount") if k in item):
            raise ValueError("expected integer amounts and quantities")
        options = item.get("options", {})
        if not isinstance(options, dict) or not all(token_ok(k) and token_ok(v) for k, v in options.items()):
            raise ValueError("expected synthetic option tokens")
    return payload


def main():
    try:
        baseline, candidate = (order_file(arg) for arg in sys.argv[1:])
        print("ORDER_GATE_REQUEST " + datetime.now(timezone.utc).isoformat(), flush=True)
        code, result = decide(request_result(baseline, candidate))
    except (KeyError, OSError, ValueError, RecursionError):
        code, result = 2, "UNVERIFIED: invalid synthetic fixture, unavailable API, or unexpected response."
    print(result, flush=True)
    if summary := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as out:
            out.write("### ACB checkout regression\n\n" + result + "\n\n")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
