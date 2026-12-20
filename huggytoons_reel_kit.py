#!/usr/bin/env python3
"""HuggyToons Reel Kit.

A small, dependency-free command-line tool that turns a wholesome family
story idea into a ready-to-produce short-form reel plan: a hook, timed
scenes with exact English dialogue, a caption, five hashtags, a pinned
comment and cover text.

It can also generate copyable image/video prompts per scene and a weekly
content calendar (7 days x 2 upload slots).

Examples:
    python3 huggytoons_reel_kit.py --topic "She saved her last cookie for Daddy"
    python3 huggytoons_reel_kit.py --random --seed 7 --format json
    python3 huggytoons_reel_kit.py --list-topics --category seasonal
    python3 huggytoons_reel_kit.py --topic "Daddy, I found you" --prompts
    python3 huggytoons_reel_kit.py --calendar --seed 3 --output week.md
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from dataclasses import asdict, dataclass, field
from datetime import date, timedelta
from pathlib import Path

__version__ = "0.2.0"

TOPIC_CATEGORIES: dict[str, list[str]] = {
    "father-daughter": [
        "She waited all day just for this hug",
        "She saved her last cookie for Daddy",
        "She kissed Daddy's boo-boo better",
        "Her drawing melted Daddy's heart",
        "Daddy, I found you",
        "She packed Daddy's lunch with a heart note",
        "She fell asleep hugging Daddy's photo",
        "She gave Daddy her favourite teddy",
        "She hid Daddy's shoes so he would stay home",
        "She taught Daddy how to braid her hair",
    ],
    "mother-daughter": [
        "No kiss, Mommy, my Daddy",
        "She braided Mommy's hair for the first time",
        "She saved Mommy a seat at her tea party",
        "She copied Mommy's makeup with crayons",
        "She whispered her secret only to Mommy",
    ],
    "family": [
        "The family hug that fixed a bad day",
        "She made everyone hold hands before dinner",
        "Grandma's story made the whole family cry happy tears",
        "She gave her baby brother her favourite blanket",
        "The whole family danced in the kitchen",
    ],
    "seasonal": [
        "She hung a stocking for Daddy",
        "She left cookies and a note for Santa",
        "She decorated the tree with paper hearts",
        "She made a birthday card bigger than herself",
        "She shared her umbrella with Daddy in the rain",
    ],
}

# Flat list kept for backward compatibility with v0.1.0.
TOPICS: list[str] = [topic for topics in TOPIC_CATEGORIES.values() for topic in topics]

MOODS: dict[str, dict[str, str]] = {
    "cute": {
        "hook": "Wait for the hug at the end",
        "payoff": "I love you more, sweetheart.",
        "emoji": "🥺❤️",
    },
    "funny": {
        "hook": "Her reaction at the end is priceless",
        "payoff": "You win, princess. You always win.",
        "emoji": "😂❤️",
    },
    "emotional": {
        "hook": "This one will make you call your dad",
        "payoff": "You are my whole world, sweetheart.",
        "emoji": "🥹❤️",
    },
}

BASE_HASHTAGS = ["#Wholesome", "#FatherDaughter", "#CuteBaby", "#FamilyLove", "#HuggyToons"]

# Character lock: identical wording at the start of every image prompt keeps
# the same characters across scenes in image/video generators.
CHARACTER_LOCK = (
    "Cute 3D Pixar-style animation, vertical 9:16. Daddy: early 30s, short "
    "black hair, thick eyebrows, light stubble beard, navy-blue long-sleeve "
    "shirt, black watch on left wrist. Daughter: 3-4 years old, big brown "
    "eyes, rosy round cheeks, dark brown hair with side-parting and bangs, "
    "two low pigtails with yellow hair bands, cream pajamas with tiny gold "
    "star prints. Mommy (when present): long dark-brown hair, pink sweater. "
    "Cozy warm home, soft cinematic golden lamp light, heart-shaped bokeh, "
    "wholesome emotional mood, ultra-detailed, no text, no extra characters, "
    "no distorted hands."
)

DEFAULT_SLOTS = ["20:00", "23:30"]


@dataclass
class Scene:
    number: int
    seconds: str
    visual: str
    dialogue: str


@dataclass
class ReelPlan:
    title: str
    hook: str
    duration_seconds: int
    scenes: list[Scene]
    caption: str
    hashtags: list[str]
    pinned_comment: str
    cover_text: str
    mood: str = "cute"
    category: str | None = None


@dataclass
class ScenePrompts:
    scene: int
    seconds: str
    image_prompt: str
    video_prompt: str


@dataclass
class CalendarEntry:
    date: str
    weekday: str
    slot: str
    topic: str
    category: str
    mood: str
    hook: str


def title_case(topic: str) -> str:
    """Return a clean title, keeping small words lowercase in the middle."""
    small = {"a", "an", "the", "for", "of", "to", "in", "on", "my"}
    words = re.sub(r"\s+", " ", topic.strip().strip(".!")).split(" ")
    return " ".join(
        word if index and word.lower() in small else word[:1].upper() + word[1:]
        for index, word in enumerate(words)
    )


def scene_times(duration: int, count: int = 4) -> list[str]:
    """Split a duration into `count` near-equal, human-readable ranges."""
    bounds = [round(duration * i / count) for i in range(count + 1)]
    return [f"{bounds[i]}-{bounds[i + 1]}s" for i in range(count)]


def category_of(topic: str) -> str | None:
    """Return the built-in category containing `topic`, if any."""
    for category, topics in TOPIC_CATEGORIES.items():
        if topic in topics:
            return category
    return None


def topics_for(category: str | None = None) -> list[str]:
    if category is None:
        return list(TOPICS)
    if category not in TOPIC_CATEGORIES:
        raise ValueError(
            f"category must be one of: {', '.join(sorted(TOPIC_CATEGORIES))}"
        )
    return list(TOPIC_CATEGORIES[category])


def build_plan(
    topic: str,
    duration: int = 20,
    mood: str = "cute",
    category: str | None = None,
) -> ReelPlan:
    if not topic.strip():
        raise ValueError("topic must not be empty")
    if not 12 <= duration <= 60:
        raise ValueError("duration must be between 12 and 60 seconds")
    if mood not in MOODS:
        raise ValueError(f"mood must be one of: {', '.join(sorted(MOODS))}")
    if category is not None and category not in TOPIC_CATEGORIES:
        raise ValueError(
            f"category must be one of: {', '.join(sorted(TOPIC_CATEGORIES))}"
        )

    title = title_case(topic)
    style = MOODS[mood]
    times = scene_times(duration)
    scenes = [
        Scene(
            1,
            times[0],
            "Warm evening light. Daddy comes home tired; his little daughter "
            "notices him before he notices her.",
            'Daughter: "Daddy... look at me."',
        ),
        Scene(
            2,
            times[1],
            f"The heart of the story: {topic.strip().rstrip('.').lower()}. "
            "Hold this beat a little longer than feels comfortable.",
            'Daddy: "Is that for me, sweetheart?"',
        ),
        Scene(
            3,
            times[2],
            "Close-up on Daddy's face as it softens. He kneels down to her level.",
            'Daughter: "I love you, Daddy."',
        ),
        Scene(
            4,
            times[3],
            "The payoff hug. Slow push-in, soft music, hold the final frame "
            "for the cover image.",
            f'Daddy: "{style["payoff"]}"',
        ),
    ]
    return ReelPlan(
        title=title,
        hook=style["hook"],
        duration_seconds=duration,
        scenes=scenes,
        caption=f"{title} {style['emoji']}",
        hashtags=BASE_HASHTAGS,
        pinned_comment="Tag your dad ❤️",
        cover_text=title.upper(),
        mood=mood,
        category=category or category_of(topic),
    )


def build_prompts(plan: ReelPlan) -> list[ScenePrompts]:
    """Copyable image + video prompt for every scene of a plan.

    Each image prompt starts with the identical character lock so faces stay
    consistent; each video prompt carries the exact dialogue and bans
    subtitles/on-screen text.
    """
    prompts = []
    for scene in plan.scenes:
        image_prompt = f"{CHARACTER_LOCK} Scene: {scene.visual}"
        video_prompt = (
            "Animate this image, vertical 9:16, smooth 3D Pixar-style motion. "
            f"{scene.visual} "
            "American English voices. Speak exactly this dialogue, no other "
            f"words: {scene.dialogue} "
            "No subtitles, no on-screen text."
        )
        prompts.append(
            ScenePrompts(
                scene=scene.number,
                seconds=scene.seconds,
                image_prompt=image_prompt,
                video_prompt=video_prompt,
            )
        )
    return prompts


def build_calendar(
    days: int = 7,
    slots: list[str] | None = None,
    seed: int | None = None,
    start: date | None = None,
    category: str | None = None,
) -> list[CalendarEntry]:
    """A content calendar: `days` x upload slots, topics without repeats.

    Topics are drawn (seeded, so reproducible) from one category or all of
    them; moods rotate so the week does not feel samey. If more slots are
    requested than topics exist, topics repeat only after the pool is used up.
    """
    if days < 1:
        raise ValueError("days must be at least 1")
    slots = slots or list(DEFAULT_SLOTS)
    if not slots:
        raise ValueError("at least one slot is required")
    pool = topics_for(category)
    rng = random.Random(seed)
    order = pool[:]
    rng.shuffle(order)
    moods = sorted(MOODS)
    start = start or date.today()
    entries: list[CalendarEntry] = []
    index = 0
    for day_offset in range(days):
        day = start + timedelta(days=day_offset)
        for slot in slots:
            if index >= len(order):
                order = pool[:]
                rng.shuffle(order)
                index = 0
            topic = order[index]
            index += 1
            mood = moods[len(entries) % len(moods)]
            entries.append(
                CalendarEntry(
                    date=day.isoformat(),
                    weekday=day.strftime("%A"),
                    slot=slot,
                    topic=topic,
                    category=category_of(topic) or category or "custom",
                    mood=mood,
                    hook=MOODS[mood]["hook"],
                )
            )
    return entries


def render_markdown(plan: ReelPlan, prompts: list[ScenePrompts] | None = None) -> str:
    lines = [
        f"# {plan.title}",
        "",
        f"**Hook:** {plan.hook}",
        f"**Duration:** {plan.duration_seconds} seconds, vertical 9:16",
        f"**Mood:** {plan.mood}",
    ]
    if plan.category:
        lines.append(f"**Category:** {plan.category}")
    lines += ["", "## Scenes", ""]
    for scene in plan.scenes:
        lines += [
            f"### Scene {scene.number} ({scene.seconds})",
            scene.visual,
            "",
            f"> {scene.dialogue}",
            "",
        ]
    if prompts:
        lines += ["## Prompts (copy-paste)", ""]
        for item in prompts:
            lines += [
                f"### Scene {item.scene} image prompt",
                "```",
                item.image_prompt,
                "```",
                "",
                f"### Scene {item.scene} video prompt",
                "```",
                item.video_prompt,
                "```",
                "",
            ]
    lines += [
        "## Upload pack",
        "",
        f"**Caption:** {plan.caption}",
        "",
        f"**Hashtags:** {' '.join(plan.hashtags)}",
        "",
        f"**Pinned comment:** {plan.pinned_comment}",
        "",
        f"**Cover text:** {plan.cover_text}",
        "",
    ]
    return "\n".join(lines)


def render_calendar_markdown(entries: list[CalendarEntry]) -> str:
    lines = [
        "# Weekly content calendar",
        "",
        "| Date | Day | Slot | Category | Mood | Topic |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for entry in entries:
        lines.append(
            f"| {entry.date} | {entry.weekday} | {entry.slot} | "
            f"{entry.category} | {entry.mood} | {entry.topic} |"
        )
    lines.append("")
    return "\n".join(lines)


def _emit(text: str, output: str | None) -> None:
    if output:
        Path(output).write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
        print(f"Saved to {output}", file=sys.stderr)
    else:
        print(text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Turn a wholesome family story idea into a reel plan."
    )
    parser.add_argument("--topic", help="Story idea, e.g. 'She saved her last cookie for Daddy'")
    parser.add_argument("--random", action="store_true", help="Pick a topic from the built-in list")
    parser.add_argument("--seed", type=int, help="Seed for --random/--calendar, for reproducible picks")
    parser.add_argument("--list-topics", action="store_true", help="List built-in topics and exit")
    parser.add_argument(
        "--category",
        choices=sorted(TOPIC_CATEGORIES),
        help="Limit topics/calendar to one category",
    )
    parser.add_argument("--duration", type=int, default=20, help="Reel length in seconds (12-60)")
    parser.add_argument("--mood", choices=sorted(MOODS), default="cute")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument(
        "--prompts",
        action="store_true",
        help="Include copyable image+video prompts for every scene",
    )
    parser.add_argument(
        "--calendar",
        action="store_true",
        help="Generate a content calendar instead of a single plan",
    )
    parser.add_argument("--days", type=int, default=7, help="Calendar length in days (default 7)")
    parser.add_argument(
        "--slots",
        help="Comma-separated upload slots for --calendar, e.g. '20:00,23:30'",
    )
    parser.add_argument(
        "--start",
        help="Calendar start date YYYY-MM-DD (default: today)",
    )
    parser.add_argument("--output", "-o", help="Save output to this file instead of printing")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    try:
        if args.list_topics:
            categories = (
                {args.category: TOPIC_CATEGORIES[args.category]}
                if args.category
                else TOPIC_CATEGORIES
            )
            if args.format == "json":
                _emit(json.dumps(categories, indent=2, ensure_ascii=False), args.output)
            elif args.category:
                _emit("\n".join(f"- {t}" for t in categories[args.category]), args.output)
            else:
                # v0.1.0-compatible flat list.
                _emit("\n".join(f"- {topic}" for topic in TOPICS), args.output)
            return 0

        if args.calendar:
            start = date.fromisoformat(args.start) if args.start else None
            slots = [s.strip() for s in args.slots.split(",") if s.strip()] if args.slots else None
            entries = build_calendar(
                days=args.days,
                slots=slots,
                seed=args.seed,
                start=start,
                category=args.category,
            )
            if args.format == "json":
                _emit(
                    json.dumps([asdict(e) for e in entries], indent=2, ensure_ascii=False),
                    args.output,
                )
            else:
                _emit(render_calendar_markdown(entries), args.output)
            return 0

        topic = args.topic
        if args.random:
            topic = random.Random(args.seed).choice(topics_for(args.category))
        if not topic:
            parser.error("give --topic, --random, --list-topics, or --calendar")

        plan = build_plan(
            topic, duration=args.duration, mood=args.mood, category=args.category
        )
        prompts = build_prompts(plan) if args.prompts else None
        if args.format == "json":
            data = asdict(plan)
            if prompts:
                data["prompts"] = [asdict(p) for p in prompts]
            _emit(json.dumps(data, indent=2, ensure_ascii=False), args.output)
        else:
            _emit(render_markdown(plan, prompts=prompts), args.output)
        return 0
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
