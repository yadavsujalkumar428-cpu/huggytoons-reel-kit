# HuggyToons Reel Kit

A tiny, dependency-free Python tool that turns a wholesome family story
idea into a ready-to-produce short-form reel plan — and plans a whole week
of uploads.

It was built for [@huggytoons](https://www.instagram.com/huggytoons/),
a channel of cute father-daughter animated reels, but anyone making
wholesome family shorts can use it.

## What it generates

- A scroll-stopping hook
- Four timed scenes with visuals and exact English dialogue
- Copyable **image + video prompts** per scene, with a character lock so
  faces stay consistent across scenes
- A caption, five hashtags, a pinned comment and cover text
- A **weekly content calendar**: 7 days x 2 upload slots, no repeated topics
- 25 built-in topics in four categories: `father-daughter`,
  `mother-daughter`, `family`, `seasonal`

## Requirements

Python 3.10 or newer. No third-party packages.

## Usage

Generate a plan from your own idea:

```bash
python3 huggytoons_reel_kit.py --topic "She saved her last cookie for Daddy"
```

Pick a built-in topic (use `--seed` for a reproducible pick, `--category`
to limit the pool):

```bash
python3 huggytoons_reel_kit.py --random --seed 7
python3 huggytoons_reel_kit.py --random --category seasonal
python3 huggytoons_reel_kit.py --list-topics
python3 huggytoons_reel_kit.py --list-topics --category family
```

Add copyable image/video prompts for every scene (paste them into your
favourite image/video generator, e.g. Google Flow):

```bash
python3 huggytoons_reel_kit.py --topic "Daddy, I found you" --prompts
python3 huggytoons_reel_kit.py --topic "Daddy, I found you" --prompts --format json
```

Plan a whole week (default: 7 days, slots 20:00 and 23:30):

```bash
python3 huggytoons_reel_kit.py --calendar --seed 3
python3 huggytoons_reel_kit.py --calendar --days 14 --slots "12:00,20:00" \
    --start 2026-12-21 --format json
```

Save any output to a file, change length/mood, or get JSON:

```bash
python3 huggytoons_reel_kit.py --calendar --seed 3 --output week.md
python3 huggytoons_reel_kit.py --topic "Her drawing melted Daddy's heart" \
    --duration 24 --mood emotional --format json
```

## Example output

```markdown
# She Saved Her Last Cookie for Daddy

**Hook:** Wait for the hug at the end
**Duration:** 20 seconds, vertical 9:16

## Scenes

### Scene 1 (0-5s)
Warm evening light. Daddy comes home tired; his little daughter
notices him before he notices her.

> Daughter: "Daddy... look at me."
...
```

Full generated samples live in [`examples/`](examples/): a complete plan
with prompts and a weekly calendar.

## Running the tests

```bash
python3 -m unittest discover -s tests -v
```

## Contributing

New wholesome topics, moods and output formats are welcome — see
[CONTRIBUTING.md](CONTRIBUTING.md). Release history is in
[CHANGELOG.md](CHANGELOG.md).

## License

MIT — see [LICENSE](LICENSE).
