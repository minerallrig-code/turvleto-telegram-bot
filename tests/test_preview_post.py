import unittest
from scripts.preview_post import build_preview


class PreviewTests(unittest.TestCase):
    def test_approved_post_is_dry_run_only(self):
        result = build_preview({"status": "approved", "text": "Test post"},
                               "turvleto_channel", {"turvleto_channel"})
        self.assertFalse(result["send_performed"])
        self.assertEqual(result["mode"], "dry_run")
        self.assertEqual(len(result["idempotency_key"]), 64)

    def test_unapproved_draft_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "approved"):
            build_preview({"status": "draft", "text": "Test"},
                          "turvleto_channel", {"turvleto_channel"})

    def test_unknown_destination_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "allowlisted"):
            build_preview({"status": "approved", "text": "Test"},
                          "other_chat", {"turvleto_channel"})

    def test_empty_and_oversized_text_are_rejected(self):
        with self.assertRaises(ValueError):
            build_preview({"status": "approved", "text": " "},
                          "turvleto_channel", {"turvleto_channel"})
        with self.assertRaisesRegex(ValueError, "4096"):
            build_preview({"status": "approved", "text": "x" * 4097},
                          "turvleto_channel", {"turvleto_channel"})


if __name__ == "__main__":
    unittest.main()
