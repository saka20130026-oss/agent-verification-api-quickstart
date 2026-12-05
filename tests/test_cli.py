"""Run both installed entry-points, with HTTP handled by an isolated test fixture."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

FIXTURE = r'''
import io
import json
import os
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
import acb_trial.cli as cli

KEY = "sk_trial_" + "sample-in-memory-only_" + "x" * 21
def stream(body):
    return io.BytesIO(json.dumps(body).encode())
class Opener:
    def open(self, request, *, timeout):
        url = urlsplit(request.full_url)
        method = request.get_method()
        mode = os.environ["ACB_FIXTURE"]
        assert url.netloc == "agent-credit-bureau-v3.onrender.com" and url.scheme == "https"
        if url.path == "/v1/keys/trial":
            assert method == "POST" and request.get_header("Authorization") is None
            if mode == "limited":
                raise HTTPError(request.full_url, 429, "limit", {}, stream({}))
            return stream({"api_key": KEY, "remaining_credits": 3,
                           "example": {"agent_id": "benchmark-order-01",
                                       "agent_version": "reference-v1",
                                       "task_type": "order-total-krw"}})
        assert method == "GET" and request.get_header("Authorization") == "Bearer " + KEY
        assert url.path == "/v1/agents/benchmark-order-01/verify"
        params = parse_qs(url.query)
        assert params["agent_version"] == ["reference-v1"] and params["task_type"] == ["order-total-krw"] and len(params["nonce"][0]) >= 22
        if mode.startswith("expired"):
            polar = "https://checkout.polar.sh/checkout/test-session" if mode == "expired" else "https://polar.sh@evil.example/checkout"
            raise HTTPError(request.full_url, 402, "out", {}, stream(
                {"checkout_url": polar, "claim_token": "never-print-this"}))
        if mode == "oversize":
            return io.BytesIO(b"x" * (cli.MAX_BYTES + 1))
        return stream({"source": "controlled_benchmark", "remaining_credits": 2,
                       "score": {"credit_score": 68, "grade": "A"},
                       "history": [1, 2, 3, 4, 5, 6], "verification_signature": "test-signature"})
cli.build_opener = lambda *args: Opener()
'''


class InstalledEntryPoints(unittest.TestCase):
    def invoke(self, mode, module=False, *, env_key=None):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "sitecustomize.py").write_text(FIXTURE, encoding="utf-8")
            env = os.environ.copy()
            env.pop("ACB_TRIAL_KEY", None)
            if env_key is not None:
                env["ACB_TRIAL_KEY"] = env_key
            env.update(ACB_FIXTURE=mode, PYTHONPATH=tmp)
            entrypoint = Path(sys.executable).with_name("acb-trial" + (".exe" if os.name == "nt" else ""))
            cmd = [sys.executable, "-m", "acb_trial"] if module else [str(entrypoint)]
            return subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=15)

    def test_issue_and_lookup_console(self):
        r = self.invoke("success")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("68/100, grade A", r.stdout)
        self.assertIn("Evidence cases: 6", r.stdout)
        self.assertIn("Free lookups left: 2", r.stdout)
        self.assertNotIn("sample-in-memory-only", r.stdout + r.stderr)

    def test_module_daily_limit(self):
        r = self.invoke("limited", module=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("daily trial limit", r.stderr)

    def test_checkout_starts_new_portal_flow_and_does_not_show_claim(self):
        r = self.invoke("expired")
        self.assertEqual(r.returncode, 1)
        self.assertIn("https://agent-credit-bureau-v3.onrender.com/portal", r.stderr)
        self.assertIn("start a new checkout", r.stderr)
        self.assertIn("claim your paid API key", r.stderr)
        self.assertNotIn("checkout.polar.sh/checkout/test-session", r.stdout + r.stderr)
        self.assertNotIn("never-print-this", r.stdout + r.stderr)

    def test_checkout_rejects_userinfo_and_nonpolar_host(self):
        r = self.invoke("expired-malicious")
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("evil.example", r.stdout + r.stderr)

    def test_response_size_bounded(self):
        r = self.invoke("oversize")
        self.assertEqual(r.returncode, 1)
        self.assertIn("larger than expected", r.stderr)

    def test_paid_key_cannot_be_used_by_trial_client(self):
        r = self.invoke("success", env_key="sk_live_" + "sample-in-memory-only_" + "x" * 21)
        self.assertEqual(r.returncode, 1)
        self.assertIn("valid trial key was not available", r.stderr)
        self.assertNotIn("sample-in-memory-only", r.stdout + r.stderr)
