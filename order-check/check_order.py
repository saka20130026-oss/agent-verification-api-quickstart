"""CI example for synthetic/redacted KRW orders. Never sends purchases or payments."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import sys
from urllib.request import HTTPRedirectHandler, Request, build_opener

URL = "https://agent-credit-bureau-v3.onrender.com/v1/verify-order"
LIMIT = 32 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def sample(hold):
    baseline = {
        "currency": "KRW",
        "items": [{
            "line_id": "line-1", "sku": "keyboard", "quantity": 1,
            "unit_price": 18000, "discount_amount": 2000,
            "options": {"layout": "KR"},
        }],
        "total_amount": 16000,
    }
    candidate = deepcopy(baseline)
    if hold:
        del candidate["items"][0]["options"]["layout"]
    return baseline, candidate


def read_order(name):
    with Path(name).open("rb") as file:
        raw = file.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("order too large")
    order = json.loads(raw)
    if not isinstance(order, dict):
        raise ValueError("order must be an object")
    return order


def request_result(baseline, candidate):
    body = json.dumps(
        {"baseline_order": baseline, "candidate_order": candidate},
        allow_nan=False, separators=(",", ":"),
    ).encode()
    if len(body) > LIMIT:
        raise ValueError("pair too large")
    req = Request(URL, method="POST", data=body, headers={
        "Content-Type": "application/json", "Accept": "application/json",
        "User-Agent": "ACB-Order-Gate-Example/0.1",
    })
    with build_opener(NoRedirect()).open(req, timeout=15) as resp:
        if resp.status != 200:
            raise ValueError("status")
        raw = resp.read(256 * 1024 + 1)
    if len(raw) > 256 * 1024:
        raise ValueError("response too large")
    return json.loads(raw)


def decide(result):
    if not isinstance(result, dict):
        raise ValueError("result is not an object")
    status, reasons, summary = (result.get(n) for n in ("status", "diff_reasons", "summary"))
    if not isinstance(summary, dict) or summary.get("currency") != "KRW":
        raise ValueError("invalid summary")
    if not isinstance(reasons, list) or any(
        not isinstance(x, dict) or not isinstance(x.get("code"), str)
        or re.fullmatch(r"[A-Z_]{1,48}", x["code"]) is None for x in reasons
    ):
        raise ValueError("invalid reasons")
    if status == "PASS" and not reasons:
        return 0, "PASS: synthetic check passed"
    if status == "HOLD" and reasons:
        return 1, "HOLD: " + ", ".join(dict.fromkeys(x["code"] for x in reasons))
    raise ValueError("invalid or inconsistent status")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", choices=("pass", "hold"))
    parser.add_argument("--baseline", help="independent synthetic/redacted expected order JSON")
    parser.add_argument("--candidate", help="synthetic/redacted output JSON from the new version")
    args = parser.parse_args(argv)
    if args.sample and (args.baseline or args.candidate) or not args.sample and not (args.baseline and args.candidate):
        parser.error("use --sample pass|hold OR --baseline FILE --candidate FILE")
    try:
        pair = sample(args.sample == "hold") if args.sample else (read_order(args.baseline), read_order(args.candidate))
        code, message = decide(request_result(*pair))
    except (OSError, ValueError, RecursionError):
        print("UNVERIFIED: request failed, the fixture is invalid, or the response was unexpected. Do not deploy.", file=sys.stderr)
        return 2
    print(message)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
