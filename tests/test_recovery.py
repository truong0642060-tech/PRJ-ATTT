import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "recovery"))

import account_recovery
from identity_verification import verify_identity


class TestRecovery(unittest.TestCase):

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

    def test_valid_identity(self):
        self.assertTrue(
            verify_identity(
                "student01",
                "SV001",
                "student01@example.com"
            )
        )

    def test_invalid_identity(self):
        self.assertFalse(
            verify_identity(
                "student01",
                "SV999",
                "student01@example.com"
            )
        )

    def test_valid_password_request(self):
        result = account_recovery.request_recovery(
            "student01",
            "SV001",
            "student01@example.com",
            "PASSWORD"
        )

        self.assertEqual(
            result["status"], "PENDING_REVIEW"
        )

    def test_valid_totp_request(self):
        result = account_recovery.request_recovery(
            "student01",
            "SV001",
            "student01@example.com",
            "TOTP"
        )

        self.assertEqual(
            result["status"], "PENDING_REVIEW"
        )

    def test_unauthorized_recovery(self):
        result = account_recovery.request_recovery(
            "student01",
            "SV999",
            "student01@example.com",
            "TOTP"
        )

        self.assertEqual(result["status"], "DENIED")
        self.assertEqual(
            result["reason"], "IDENTITY_MISMATCH"
        )

    def test_invalid_recovery_type(self):
        result = account_recovery.request_recovery(
            "student01",
            "SV001",
            "student01@example.com",
            "UNKNOWN"
        )

        self.assertEqual(result["status"], "DENIED")

    def test_audit_log_created(self):
        account_recovery.request_recovery(
            "student01",
            "SV001",
            "student01@example.com",
            "TOTP"
        )

        self.assertTrue(
            account_recovery.LOG_FILE.exists()
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)