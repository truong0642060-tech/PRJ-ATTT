import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "recovery"))

import account_recovery
from recovery_approval import review_recovery


class TestApproval(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        log_dir = Path(self.temp.name)

        patcher = patch.multiple(
            account_recovery,
            LOG_DIR=log_dir,
            LOG_FILE=log_dir / "audit.jsonl"
        )

        patcher.start()
        self.addCleanup(patcher.stop)

    def create_request(self, student_id="SV001"):
        return account_recovery.request_recovery(
            "student01",
            student_id,
            "student01@example.com",
            "TOTP"
        )

    def test_approved_recovery(self):
        request = self.create_request()

        result = review_recovery(
            request["request_id"],
            "admin01",
            True,
            "LAB-EVIDENCE-001"
        )

        self.assertEqual(result["status"], "APPROVED")

    def test_unverified_identity(self):
        request = self.create_request()

        result = review_recovery(
            request["request_id"],
            "admin01",
            False
        )

        self.assertEqual(result["status"], "DENIED")

    def test_denied_request_cannot_be_approved(self):
        request = self.create_request("SV999")

        with self.assertRaises(ValueError):
            review_recovery(
                request["request_id"],
                "admin01",
                True,
                "LAB-EVIDENCE-002"
            )

    def test_duplicate_approval(self):
        request = self.create_request()

        review_recovery(
            request["request_id"],
            "admin01",
            True,
            "LAB-EVIDENCE-003"
        )

        with self.assertRaises(ValueError):
            review_recovery(
                request["request_id"],
                "admin01",
                True,
                "LAB-EVIDENCE-003"
            )

    def test_missing_evidence(self):
        request = self.create_request()

        with self.assertRaises(ValueError):
            review_recovery(
                request["request_id"],
                "admin01",
                True
            )

    def test_unknown_request(self):
        self.create_request()

        with self.assertRaises(ValueError):
            review_recovery(
                "invalid-request-id",
                "admin01",
                True,
                "LAB-EVIDENCE-004"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)