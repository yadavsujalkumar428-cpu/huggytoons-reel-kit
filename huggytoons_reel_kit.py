#!/usr/bin/env python3
"""HuggyToons Reel Kit.

A small, dependency-free command-line tool that turns a wholesome family
story idea into a ready-to-produce short-form reel plan: a hook, timed
scenes with exact English dialogue, a caption, five hashtags, a pinned
comment and cover text.

Example:
    python3 huggytoons_reel_kit.py --topic "She saved her last cookie for Daddy"
    python3 huggytoons_reel_kit.py --random --seed 7 --format json
    python3 huggytoons_reel_kit.py --list-topics
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from dataclasses import asdict, dataclass

TOPICS: list[str] = [
    "She waited all day just for this hug",
    "She saved her last cookie for Daddy",
    "She kissed Daddy's boo-boo better",
    "Her drawing melted Daddy's heart",
    "She hung a stocking for Daddy",
    "Daddy, I found you",
    "No kiss, Mommy, my Daddy",
    "She packed Daddy's lunch with a heart note",
    "She fell asleep hugging Daddy's photo",
    "She gave Daddy her favourite teddy",
]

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


def build_plan(topic: str, duration: int = 20, mood: str = "cute") -> ReelPlan:
    if not topic.strip():
        raise ValueError("topic must not be empty")
    if not 12 <= duration <= 60:
        raise ValueError("duration must be between 12 and 60 seconds")
    if mood not in MOODS:
        raise ValueError(f"mood must be one of: {', '.join(sorted(MOODS))}")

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
    )


def render_markdown(plan: ReelPlan) -> str:
    lines = [
        f"# {plan.title}",
        "",
        f"**Hook:** {plan.hook}",
        f"**Duration:** {plan.duration_seconds} seconds, vertical 9:16",
        "",
        "## Scenes",
        "",
    ]
    for scene in plan.scenes:
        lines += [
            f"### Scene {scene.number} ({scene.seconds})",
            scene.visual,
            "",
            f"> {scene.dialogue}",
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Turn a wholesome family story idea into a reel plan."
    )
    parser.add_argument("--topic", help="Story idea, e.g. 'She saved her last cookie for Daddy'")
    parser.add_argument("--random", action="store_true", help="Pick a topic from the built-in list")
    parser.add_argument("--seed", type=int, help="Seed for --random, for reproducible picks")
    parser.add_argument("--list-topics", action="store_true", help="List built-in topics and exit")
    parser.add_argument("--duration", type=int, default=20, help="Reel length in seconds (12-60)")
    parser.add_argument("--mood", choices=sorted(MOODS), default="cute")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = parser.parse_args(argv)

    if args.list_topics:
        print("\n".join(f"- {topic}" for topic in TOPICS))
        return 0

    topic = args.topic
    if args.random:
        topic = random.Random(args.seed).choice(TOPICS)
    if not topic:
        parser.error("give --topic, --random, or --list-topics")

    try:
        plan = build_plan(topic, duration=args.duration, mood=args.mood)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps(asdict(plan), indent=2, ensure_ascii=False))
    else:
        print(render_markdown(plan))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
