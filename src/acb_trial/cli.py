"""Request a free trial key and run one controlled benchmark; never purchase."""
import argparse
import json
import os
import re
import secrets
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ORIGIN = "https://agent-credit-bureau-v3.onrender.com"
MAX_BYTES = 128 * 1024
TIMEOUT = 15
EXAMPLE = {
    "agent_id": "benchmark-order-01",
    "agent_version": "reference-v1",
    "task_type": "order-total-krw",
}
_ID = re.compile(r"[A-Za-z0-9._-]{1,80}\Z", re.ASCII)
_KEY = re.compile(r"sk_trial_[A-Za-z0-9_-]{43}\Z", re.ASCII)
_SAFE_LABEL = re.compile(r"[A-Za-z0-9_.-]{1,100}\Z", re.ASCII)


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class TrialError(RuntimeError):
    """A message safe to show to an end user."""


def _checkout_url(value):
    if not isinstance(value, str) or len(value) > 1000 or any(ord(c) < 33 or ord(c) > 126 for c in value):
        return None
    try:
        url = urlsplit(value)
        host = url.hostname or ""
        if (url.scheme != "https" or url.netloc != host or not url.path.startswith("/")
                or (host != "polar.sh" and not host.endswith(".polar.sh"))):
            return None
    except ValueError:
        return None
    return url.geturl()


def _read_payload(response):
    raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise TrialError("The API response was larger than expected.")
    try:
        data = json.loads(raw)
    except (UnicodeError, ValueError):
        raise TrialError("The API did not return valid JSON.") from None
    if not isinstance(data, dict):
        raise TrialError("The API response was not a JSON object.")
    return data


def _request(method, path, token=None):
    # Redirects are disabled: the trial credential must stay on the fixed API origin.
    headers = {"Accept": "application/json", "User-Agent": "acb-trial/0.1"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(ORIGIN + path, method=method, headers=headers)
    try:
        with build_opener(_NoRedirect()).open(req, timeout=TIMEOUT) as response:
            return _read_payload(response)
    except HTTPError as error:
        with error:
            if error.code == 429:
                raise TrialError("The daily trial limit has been reached for this connection or the service. Try again later.") from None
            if error.code == 402:
                try:
                    payload = _read_payload(error)
                except TrialError:
                    payload = {}
                url = _checkout_url(payload.get("checkout_url"))
                raise TrialError(
                    "All 3 free lookups have been used. Upgrade for 100 lookups at $9/month. "
                    f"{'Polar checkout: ' + url + '  ' if url else ''}"
                    f"Use the portal to complete payment and claim a paid API key: {ORIGIN}/"
                ) from None
            if error.code in (401, 403) and token:
                raise TrialError("This trial key was rejected or expired. Use the portal to get a valid key.") from None
            if error.code in (404, 503) and path == "/v1/keys/trial":
                raise TrialError("Free trial issuance is unavailable right now. See the developer portal for options.") from None
            raise TrialError(f"The API returned HTTP {error.code}. No payment was made.") from None
    except (OSError, URLError):
        raise TrialError("Could not reach the API over HTTPS. Check your connection and try again.") from None


def _remaining(data):
    value = data.get("remaining_credits")
    return str(value) if type(value) is int and 0 <= value <= 3 else "not returned"


def _run():
    supplied_key = os.environ.get("ACB_TRIAL_KEY")
    data = _request("POST", "/v1/keys/trial") if supplied_key is None else {"api_key": supplied_key}
    token = data.get("api_key")
    if not isinstance(token, str) or not _KEY.fullmatch(token):
        raise TrialError("A valid trial key was not available.")
    example = data.get("example", EXAMPLE)
    if not isinstance(example, dict):
        raise TrialError("The API did not return a usable benchmark example.")
    def field(name):
        value = example.get(name)
        if not isinstance(value, str) or not _ID.fullmatch(value):
            raise TrialError("The API did not return a usable benchmark example.")
        return value
    agent_id, version, task = (field(name) for name in ("agent_id", "agent_version", "task_type"))
    query = urlencode({"agent_version": version, "task_type": task, "nonce": secrets.token_urlsafe(24)})
    result = _request("GET", f"/v1/agents/{agent_id}/verify?{query}", token)
    if result.get("source") != "controlled_benchmark":
        raise TrialError("The API did not return controlled benchmark evidence.")
    score = result.get("score")
    score = score if isinstance(score, dict) else {}
    points = score.get("credit_score")
    grade = score.get("grade")
    if type(points) not in (int, float) or not 0 <= points <= 100 or grade not in ("A", "B", "C", "D", "E", "F"):
        raise TrialError("The response did not include a usable benchmark score.")
    history = result.get("history")
    signature = bool(result.get("verification_signature"))
    print(f"{agent_id} (synthetic benchmark, not a real-agent rating): {points:g}/100, grade {grade}.")
    print(f"Evidence cases: {len(history) if isinstance(history, list) else 'not returned'}. "
          f"Signature: {'present (not independently verified)' if signature else 'not returned'}. "
          f"Free lookups left: {_remaining(result)}.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        return _run()
    except TrialError as exc:
        print(f"acb-trial: {exc}", file=sys.stderr)
        return 1
