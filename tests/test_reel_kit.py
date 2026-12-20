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


class TestV020Features(unittest.TestCase):
    def test_categories_cover_flat_topics(self):
        from huggytoons_reel_kit import TOPICS, TOPIC_CATEGORIES, category_of

        self.assertGreaterEqual(len(TOPICS), 25)
        self.assertEqual(
            len(TOPICS), sum(len(v) for v in TOPIC_CATEGORIES.values())
        )
        self.assertEqual(category_of("She hung a stocking for Daddy"), "seasonal")
        self.assertIsNone(category_of("A brand new idea"))

    def test_prompts_have_character_lock_and_exact_dialogue(self):
        from huggytoons_reel_kit import CHARACTER_LOCK, build_prompts

        plan = build_plan("Daddy, I found you")
        prompts = build_prompts(plan)
        self.assertEqual(len(prompts), 4)
        for prompt, scene in zip(prompts, plan.scenes):
            self.assertTrue(prompt.image_prompt.startswith(CHARACTER_LOCK))
            self.assertIn(scene.dialogue, prompt.video_prompt)
            self.assertIn("No subtitles", prompt.video_prompt)

    def test_calendar_is_7_days_2_slots_no_repeats(self):
        from datetime import date

        from huggytoons_reel_kit import build_calendar

        entries = build_calendar(seed=3, start=date(2026, 12, 21))
        self.assertEqual(len(entries), 14)
        self.assertEqual(len({e.topic for e in entries}), 14)
        self.assertEqual(entries[0].date, "2026-12-21")
        self.assertEqual(entries[0].weekday, "Monday")
        self.assertEqual([e.slot for e in entries[:2]], ["20:00", "23:30"])
        # Reproducible with the same seed.
        self.assertEqual(entries, build_calendar(seed=3, start=date(2026, 12, 21)))

    def test_calendar_category_and_validation(self):
        from huggytoons_reel_kit import build_calendar

        entries = build_calendar(days=2, category="seasonal", seed=1)
        self.assertTrue(all(e.category == "seasonal" for e in entries))
        with self.assertRaises(ValueError):
            build_calendar(days=0)
        with self.assertRaises(ValueError):
            build_calendar(category="scary")

    def test_cli_calendar_prompts_and_output_file(self):
        import contextlib
        import io
        import tempfile
        from pathlib import Path

        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = main(
                ["--calendar", "--seed", "3", "--start", "2026-12-21", "--format", "json"]
            )
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(buffer.getvalue())), 14)

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "plan.md"
            with contextlib.redirect_stderr(io.StringIO()):
                code = main(
                    ["--topic", "Daddy, I found you", "--prompts", "-o", str(out)]
                )
            self.assertEqual(code, 0)
            text = out.read_text(encoding="utf-8")
            self.assertIn("## Prompts (copy-paste)", text)
            self.assertIn("image prompt", text)
