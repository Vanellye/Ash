import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest
from datetime import datetime, timedelta, timezone


ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "eria-ethics-human-approval.yml"


def approval_script():
    source = WORKFLOW.read_text(encoding="utf-8")
    match = re.search(
        r"(?m)^          python3 - <<'PY'\n(?P<script>.*?)^          PY$",
        source,
        re.DOTALL,
    )
    if not match:
        raise AssertionError("approval checkpoint Python heredoc was not found")
    script = textwrap.dedent(match.group("script"))
    compile(script, str(WORKFLOW), "exec")
    return script


class ApprovalCheckpointWorkflowTests(unittest.TestCase):
    def run_checkpoint(self, **overrides):
        env = os.environ.copy()
        env.update({
            "REQUEST_ID": "ERIA-TEST-0001",
            "OPERATION": "record_review_checkpoint",
            "TARGET_COMMIT": "a" * 40,
            "SCOPE": "repository:read,checkpoint:record",
            "REQUEST_DIGEST": "b" * 64,
            "EXPIRES_AT": (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat(),
            "REQUESTED_BY": "synthetic-requester",
            "REPOSITORY": "Vanellye/Ash",
            "WORKFLOW_RUN": "https://example.invalid/workflow/1",
        })
        env.update(overrides)
        with tempfile.TemporaryDirectory() as temp:
            result = subprocess.run(
                [sys.executable, "-c", approval_script()],
                cwd=temp,
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            record_path = Path(temp) / "approval-evidence" / "review-checkpoint.json"
            record = json.loads(record_path.read_text()) if record_path.exists() else None
            return result, record

    def test_valid_request_writes_checkpoint_not_approval(self):
        result, record = self.run_checkpoint()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(record["status"], "review_checkpoint_recorded")
        self.assertEqual(record["scope"], ["repository:read", "checkpoint:record"])
        self.assertNotIn("approved_by", record)
        self.assertNotIn("approved_at", record)

    def test_empty_scope_is_denied(self):
        result, record = self.run_checkpoint(SCOPE=" , ")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("scope_required", result.stderr)
        self.assertIsNone(record)

    def test_expired_request_is_denied(self):
        result, record = self.run_checkpoint(EXPIRES_AT="2000-01-01T00:00:00Z")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("approval_request_expired", result.stderr)
        self.assertIsNone(record)

    def test_malformed_digest_is_denied(self):
        result, record = self.run_checkpoint(REQUEST_DIGEST="not-a-digest")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid_request_digest", result.stderr)
        self.assertIsNone(record)

    def test_unsafe_request_id_is_denied(self):
        result, record = self.run_checkpoint(REQUEST_ID="../escape")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid_request_id", result.stderr)
        self.assertIsNone(record)


if __name__ == "__main__":
    unittest.main()
