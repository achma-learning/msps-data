import datetime
import os
import sys
import types
import unittest
from unittest.mock import patch

try:
    import requests  # noqa: F401
except ModuleNotFoundError:
    requests_stub = types.ModuleType("requests")
    requests_stub.RequestException = Exception
    sys.modules["requests"] = requests_stub
try:
    import yaml  # noqa: F401
except ModuleNotFoundError:
    sys.modules["yaml"] = types.ModuleType("yaml")

from scripts import ia_upload, wayback_save


class ArchiveUploadSafetyTests(unittest.TestCase):
    def test_spam_and_permanent_rejections_are_classified(self):
        self.assertEqual(ia_upload.error_status("Your upload appears to be spam"), "blocked-account")
        self.assertEqual(ia_upload.error_status("Syntax error detected in PDF data"), "permanent")
        self.assertEqual(ia_upload.error_status("ReadTimeout"), "retry")

    def test_sensitive_exception_text_is_redacted(self):
        with patch.dict(os.environ, {"IA_ACCESS_KEY": "access-secret", "IA_SECRET_KEY": "secret-key"}):
            message = ia_upload.safe_error(
                "account@example.org access-secret secret-key"
            )
        self.assertNotIn("account@example.org", message)
        self.assertNotIn("access-secret", message)
        self.assertNotIn("secret-key", message)

    def test_error_retry_policy_excludes_permanent_and_account_blocked(self):
        self.assertTrue(ia_upload.error_is_due(None))
        self.assertFalse(ia_upload.error_is_due({"status": "permanent"}))
        self.assertFalse(ia_upload.error_is_due({"status": "blocked-account"}, account_blocked=True))
        self.assertTrue(ia_upload.error_is_due({"status": "blocked-account"}, account_blocked=False))
        last_week = (datetime.date.today() - datetime.timedelta(days=8)).isoformat()
        self.assertTrue(ia_upload.error_is_due({"status": "retry", "last_try": last_week}))

    def test_account_pause_blocks_every_pending_upload_until_cleared(self):
        docs = [{"id": "new-file"}]
        self.assertEqual(ia_upload.pending_documents(docs, {}, {
            "__account__": {"status": "blocked-account"},
        }), [])
        self.assertEqual(ia_upload.pending_documents(docs, {}, {}), docs)


class WaybackSafetyTests(unittest.TestCase):
    def test_blocked_user_response_is_recognized(self):
        class Response:
            status_code = 403

        self.assertTrue(wayback_save.blocked_user(Response(), {"status_ext": "blocked-user"}))
        self.assertFalse(wayback_save.blocked_user(Response(), {"status_ext": "forbidden"}))

    def test_legacy_blocked_rows_migrate_but_unblocked_marker_takes_precedence(self):
        self.assertTrue(wayback_save.account_is_blocked({"doc-1": {"status": "error:error:blocked-user"}}))
        self.assertFalse(wayback_save.account_is_blocked({
            "__account__": {"status": "unblocked"},
            "doc-1": {"status": "error:error:blocked-user"},
        }))

    def test_blocked_rows_resume_after_manual_account_unblock(self):
        row = {
            "url": "https://example.org/file.pdf",
            "status": "error:blocked-user",
            "tries": "1",
            "last_try": datetime.date.today().isoformat(),
        }
        doc = {"url": row["url"]}
        self.assertFalse(wayback_save.needs_work(doc, row, account_blocked=True))
        self.assertTrue(wayback_save.needs_work(doc, row, account_blocked=False))


if __name__ == "__main__":
    unittest.main()
