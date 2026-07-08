import os
import unittest

from agent import run_turn


class FallbackAgentTests(unittest.TestCase):
    def setUp(self):
        os.environ.pop("GROQ_API_KEY", None)
        os.environ.pop("NVIDIA_API_KEY", None)

    def test_fallback_updates_sentiment_when_requested(self):
        reply, patch, tool_calls, saved_id = run_turn(
            "Change sentiment to Neutral",
            {"sentiment": "Positive"},
            [],
        )
        self.assertIn("sentiment", patch)
        self.assertEqual(patch["sentiment"], "Neutral")
        self.assertEqual(saved_id, None)
        self.assertTrue(reply)

    def test_fallback_parses_full_interaction_note(self):
        reply, patch, tool_calls, saved_id = run_turn(
            "I visited Dr. Sarah on 8 July 2026. It was an in-person meeting. We discussed diabetes treatment. She was interested in the medicine, so the sentiment was positive. I shared a product brochure. Follow up on 15 July 2026.",
            {},
            [],
        )
        self.assertEqual(patch["hcp_name"], "Dr. Sarah")
        self.assertEqual(patch["interaction_date"], "2026-07-08")
        self.assertEqual(patch["interaction_type"], "In-person Visit")
        self.assertEqual(patch["sentiment"], "Positive")
        self.assertEqual(patch["discussion_topic"], "diabetes treatment")
        self.assertEqual(patch["materials_shared"], "product brochure")
        self.assertEqual(patch["followup_date"], "2026-07-15")
        self.assertTrue(tool_calls)
        self.assertTrue(reply)


if __name__ == "__main__":
    unittest.main()
