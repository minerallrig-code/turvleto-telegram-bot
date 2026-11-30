import unittest

from scripts.preview_post import build_preview, telegram_length


class PreviewTests(unittest.TestCase):
    def test_approved_post_is_dry_run_only(self):
        result = build_preview({"status": "approved", "text": "Test post"},
                               "turvleto_channel", {"turvleto_channel"})
        self.assertFalse(result["send_performed"])
        self.assertEqual(result["mode"], "dry_run")
        self.assertEqual(len(result["idempotency_key"]), 64)
        self.assertEqual(result["telegram_length_utf16"], 9)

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

    def test_astral_emoji_uses_two_utf16_units(self):
        self.assertEqual(telegram_length("🚀"), 2)
        with self.assertRaisesRegex(ValueError, "UTF-16"):
            build_preview({"status": "approved", "text": "🚀" * 2049},
                          "turvleto_channel", {"turvleto_channel"})

    def test_rejects_non_object_and_untrimmed_destination(self):
        with self.assertRaisesRegex(ValueError, "JSON object"):
            build_preview([], "turvleto_channel", {"turvleto_channel"})
        with self.assertRaisesRegex(ValueError, "trimmed"):
            build_preview({"status": "approved", "text": "Test"},
                          " turvleto_channel", {"turvleto_channel"})

    def test_rejects_c1_control_characters(self):
        with self.assertRaisesRegex(ValueError, "control"):
            build_preview({"status": "approved", "text": "bad" + chr(0x85) + "text"},
                          "turvleto_channel", {"turvleto_channel"})

    def test_allows_normal_message_line_breaks(self):
        result = build_preview({"status": "approved", "text": "Line 1\\nLine 2\\r\\nTab\\ttext"},
                               "turvleto_channel", {"turvleto_channel"})
        self.assertFalse(result["send_performed"])

    def test_idempotency_key_is_stable_for_same_payload(self):
        draft = {"status": "approved", "text": "Same message"}
        first = build_preview(draft, "turvleto_channel", {"turvleto_channel"})
        second = build_preview(draft, "turvleto_channel", {"turvleto_channel"})
        self.assertEqual(first["idempotency_key"], second["idempotency_key"])

    def test_idempotency_key_is_scoped_to_destination_and_content(self):
        draft = {"status": "approved", "text": "Same message"}
        channel = build_preview(draft, "turvleto_channel",
                                {"turvleto_channel", "turvleto_group"})
        group = build_preview(draft, "turvleto_group",
                              {"turvleto_channel", "turvleto_group"})
        changed = build_preview({"status": "approved", "text": "Changed message"},
                                 "turvleto_channel", {"turvleto_channel"})
        self.assertNotEqual(channel["idempotency_key"], group["idempotency_key"])
        self.assertNotEqual(channel["idempotency_key"], changed["idempotency_key"])


if __name__ == "__main__":
    unittest.main()
