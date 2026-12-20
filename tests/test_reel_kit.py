import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from huggytoons_reel_kit import build_plan, main, render_markdown, scene_times, title_case


class TestReelKit(unittest.TestCase):
    def test_title_case_keeps_small_words_lowercase(self):
        self.assertEqual(
            title_case("she saved her last cookie for daddy"),
            "She Saved Her Last Cookie for Daddy",
        )

    def test_scene_times_cover_the_whole_duration(self):
        self.assertEqual(scene_times(20), ["0-5s", "5-10s", "10-15s", "15-20s"])
        self.assertEqual(scene_times(21)[-1], "16-21s")

    def test_plan_has_four_scenes_and_five_hashtags(self):
        plan = build_plan("She waited all day just for this hug")
        self.assertEqual(len(plan.scenes), 4)
        self.assertEqual(len(plan.hashtags), 5)
        self.assertIn("hug", plan.caption.lower())

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            build_plan("   ")
        with self.assertRaises(ValueError):
            build_plan("A topic", duration=5)
        with self.assertRaises(ValueError):
            build_plan("A topic", mood="scary")

    def test_markdown_contains_upload_pack(self):
        text = render_markdown(build_plan("Her drawing melted Daddy's heart"))
        self.assertIn("## Upload pack", text)
        self.assertIn("Tag your dad", text)

    def test_cli_json_output(self):
        import contextlib
        import io

        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = main(["--topic", "Daddy, I found you", "--format", "json"])
        self.assertEqual(code, 0)
        data = json.loads(buffer.getvalue())
        self.assertEqual(data["title"], "Daddy, I Found You")
        self.assertEqual(len(data["scenes"]), 4)


if __name__ == "__main__":
    unittest.main()
